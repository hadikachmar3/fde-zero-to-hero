"""Connect HTTP methods and URLs to the application's Python functions.
Define request parameters and responses here; delegate application work to services.py."""

import logging
from typing import Annotated
from uuid import UUID

import psycopg
from fastapi import APIRouter, HTTPException, Path, Query
from fastapi.responses import JSONResponse
from langchain_core.exceptions import OutputParserException

from app import services
from app.assistant import explain_finding

# * Added in 06.08: the chatbot has its own objects and its own file.
from app.chatbot_schemas import ChatRequest, ChatResponse, ConversationResponse

# * Added in 06.10: the chat now goes through conversations.py, which saves it.
from app.conversations import chat, latest_conversation
from app.errors import ModelUnavailable, SearchUnavailable

# * Added in 06.05: the procedure search on its own, to check it in Swagger.
from app.knowledge import search_procedures
from app.schemas import (
    AiExplanationResponse,
    HealthResponse,
    InvestigationResponse,
    OrderLineListResponse,
    ProcedureSource,
)

# * Added in 07.01: the proposed stock transfers.
from app.transfer_schemas import TransferDecision, TransferProposal
from app.transfers import decide, get_transfer

logger = logging.getLogger(__name__)


# * The prefix combines with "/health" below to make the full URL /api/health.
router = APIRouter(prefix="/api", tags=["Environment"])


# GET is the request method. response_model documents and checks successful responses.
# The responses entry also documents the shape returned when the database fails.
@router.get(
    "/health",
    response_model=HealthResponse,
    responses={503: {"model": HealthResponse}},
)
def health() -> HealthResponse | JSONResponse:
    """Run the connection check when a client requests GET /api/health."""
    # * The service runs the application task; the route chooses its HTTP result.
    if services.can_query_database():
        return HealthResponse(status="ok", database="connected")

    result = HealthResponse(status="not_ready", database="unavailable")
    # model_dump converts the validated model to a dictionary for JSONResponse.
    return JSONResponse(status_code=503, content=result.model_dump())


# * {order_id} and {line_no} are taken from the URL, e.g. /api/v1/orders/1058/lines/1/investigation.
@router.get(
    "/v1/orders/{order_id}/lines/{line_no}/investigation",
    tags=["Investigation"],
    response_model=InvestigationResponse,
    responses={404: {"description": "No matching open line"},
               503: {"description": "Investigation data unavailable"}},
)
def investigate(
    order_id: str,
    # Path(ge=1): line numbers start at 1; FastAPI answers 422 for 0 or text.
    line_no: Annotated[int, Path(ge=1)],
) -> InvestigationResponse:
    """Return the finding for one open order line."""
    try:
        result = services.investigate_order_line(order_id, line_no)
    except psycopg.Error:
        # A safe message instead of database connection details.
        raise HTTPException(503, detail="Investigation data is unavailable.") from None

    if result is None:
        raise HTTPException(404, detail="Open order line not found.")
    return result

# Query parameters: /api/v1/order-lines?status=open&limit=5&offset=0
@router.get(
    "/v1/order-lines",
    tags=["Orders"],
    response_model=OrderLineListResponse,
    responses={503: {"description": "Order data unavailable"}},
)
def list_order_lines(
    # # This pilot supports open orders only; any other value gets 422.
    # status: Literal["open"] = "open",
    # Page size: 1 to 100, default 50.
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    # Lines to skip: 0 or more.
    offset: Annotated[int, Query(ge=0)] = 0,
) -> OrderLineListResponse:
    """Return one page of open lines with their findings."""
    try:
        return services.list_open_order_lines(limit, offset)
    except psycopg.Error:
        raise HTTPException(503, detail="Order data is unavailable.") from None
    

# * Added in 06.01: POST, because each call asks the model for a new answer.
@router.post(
    "/v1/orders/{order_id}/lines/{line_no}/explanation",
    tags=["AI assistance"],
    response_model=AiExplanationResponse,
    responses={404: {"description": "No matching open line"},
               502: {"description": "AI answer in the wrong format"},
               503: {"description": "Data or AI unavailable"}},
)
def explain_order_line(
    order_id: str,
    line_no: Annotated[int, Path(ge=1)],
) -> AiExplanationResponse:
    """Explain one open line's finding. Nothing is changed in the stock."""
    try:
        # * Python reads the finding again: the browser never sends the numbers.
        finding = services.investigate_order_line(order_id, line_no)
    except psycopg.Error:
        raise HTTPException(503, detail="Investigation data is unavailable.") from None
    if finding is None:
        raise HTTPException(404, detail="Open order line not found.")

    try:
        return explain_finding(finding)
    except psycopg.Error:
        raise HTTPException(503, detail="Procedure data is unavailable.") from None
    except OutputParserException:
        raise HTTPException(502, detail="AI returned an invalid answer format. Try again.") from None
    # * Changed in 06.05B: one message for each problem we expect. Our own mistakes become 500.
    except SearchUnavailable:
        logger.exception("Gemini failed")
        raise HTTPException(503, detail="Procedure search is unavailable. Check GOOGLE_API_KEY in .env.") from None
    except ModelUnavailable:
        logger.exception("The model failed")
        raise HTTPException(503, detail="The model is unavailable. Check Ollama and LLM_MODEL in .env.") from None


# * Added in 06.05: check what the search finds before the model sees it.
@router.get(
    "/v1/procedures/search",
    tags=["AI assistance"],
    response_model=list[ProcedureSource],
    responses={503: {"description": "Search unavailable"}},
)
def search(
    question: Annotated[str, Query(min_length=3, max_length=300)],
) -> list[ProcedureSource]:
    """Return the three procedure chunks closest to the question."""
    try:
        return search_procedures(question)
    except psycopg.Error:
        raise HTTPException(503, detail="Procedure data is unavailable.") from None
    # * Changed in 06.05B: only a Gemini problem gets this message.
    except SearchUnavailable:
        logger.exception("Gemini failed")
        raise HTTPException(503, detail="Procedure search is unavailable. Check GOOGLE_API_KEY in .env.") from None
    
    
# * Added in 06.08: one chat turn about one order line.
@router.post(
    "/v1/orders/{order_id}/lines/{line_no}/chat",
    tags=["AI assistance"],
    response_model=ChatResponse,
    responses={404: {"description": "No matching open line"},
               502: {"description": "AI answer in the wrong format"},
               503: {"description": "Data or AI unavailable"}},
)
def chat_order_line(
    order_id: str,
    line_no: Annotated[int, Path(ge=1)],
    request: ChatRequest,
) -> ChatResponse:
    """Answer one message. Python reads the finding again for every message."""
    try:
        finding = services.investigate_order_line(order_id, line_no)
    except psycopg.Error:
        raise HTTPException(503, detail="Investigation data is unavailable.") from None
    if finding is None:
        raise HTTPException(404, detail="Open order line not found.")

    try:
        reply = chat(finding, request)
        if reply is None:
            raise HTTPException(404, detail="Conversation not found for this line.")
        return reply
    except psycopg.Error:
        raise HTTPException(503, detail="Chat data is unavailable.") from None
    except OutputParserException:
        raise HTTPException(502, detail="AI returned an invalid answer format. Try again.") from None
    # * The same errors as 06.05B.
    except SearchUnavailable:
        logger.exception("Gemini failed")
        raise HTTPException(503, detail="Procedure search is unavailable. Check GOOGLE_API_KEY in .env.") from None
    except ModelUnavailable:
        logger.exception("The model failed")
        raise HTTPException(503, detail="The model is unavailable. Check Ollama and LLM_MODEL in .env.") from None

# * Added in 06.10: the saved conversation, to show it again after a refresh.
@router.get(
    "/v1/orders/{order_id}/lines/{line_no}/chat",
    tags=["AI assistance"],
    response_model=ConversationResponse,
    responses={503: {"description": "Chat data unavailable"}},
)
def get_conversation(
    order_id: str,
    line_no: Annotated[int, Path(ge=1)],
) -> ConversationResponse:
    """Return the newest conversation about this line. No turns if there is none yet."""
    try:
        return latest_conversation(order_id, line_no)
    except psycopg.Error:
        raise HTTPException(503, detail="Chat data is unavailable.") from None
    
    
    
    # * Added in 07.01: one proposed transfer, with its status right now.
@router.get(
    "/v1/transfers/{proposal_id}",
    tags=["Transfers"],
    response_model=TransferProposal,
    responses={404: {"description": "No such proposal"},
               503: {"description": "Transfer data unavailable"}},
)
def read_transfer(proposal_id: UUID) -> TransferProposal:
    """Return one proposal."""
    try:
        proposal = get_transfer(proposal_id)
    except psycopg.Error:
        raise HTTPException(503, detail="Transfer data is unavailable.") from None
    if proposal is None:
        raise HTTPException(404, detail="Proposal not found.")
    return proposal



# * Added in 07.02: the button. Only this endpoint can approve.
@router.post(
    "/v1/transfers/{proposal_id}/decision",
    tags=["Transfers"],
    response_model=TransferProposal,
    responses={404: {"description": "No such proposal"},
               409: {"description": "Already decided"},
               503: {"description": "Transfer data unavailable"}},
)
def decide_on_transfer(proposal_id: UUID, request: TransferDecision) -> TransferProposal:
    """Approve or reject one proposal. The real stock doesn't change: this is a simulation."""
    try:
        proposal = get_transfer(proposal_id)
        if proposal is None:
            raise HTTPException(404, detail="Proposal not found.")
        decided = decide(proposal, request.decision)
    except psycopg.Error:
        raise HTTPException(503, detail="Transfer data is unavailable.") from None
    if decided is None:
        raise HTTPException(409, detail="Somebody already decided on this proposal.")
    return decided

