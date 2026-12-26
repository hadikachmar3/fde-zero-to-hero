"""Save the chat in PostgreSQL, so a refresh doesn't lose it and Python owns the history."""

from uuid import uuid4

from app.chatbot import answer_chat
from app.chatbot_schemas import (
    ChatMessage,
    ChatRequest,
    ChatResponse,
    ChatTurn,
    ConversationResponse,
)
from app.config import get_settings
from app.db import fetch_chat_turns, fetch_latest_conversation_id, save_chat_turn
from app.schemas import InvestigationResponse

# * The sliding window from T19: we save every exchange, but the model reads only the last 4.
HISTORY_TURNS = 4


def recent_history(turns: list[ChatTurn]) -> list[ChatMessage]:
    """Turn the last exchanges into user/assistant messages for the model."""
    messages = []
    for turn in turns[-HISTORY_TURNS:]:
        answer = turn.reply.answer
        messages.append(ChatMessage(role="user", content=turn.question))
        messages.append(ChatMessage(role="assistant", content="\n".join([answer.summary, *answer.next_steps])))
    return messages


def chat(finding: InvestigationResponse, request: ChatRequest) -> ChatResponse | None:
    """Answer one message and save the exchange. None: the conversation isn't about this line."""
    settings = get_settings()
    turns = []
    if request.conversation_id is not None:
        rows = fetch_chat_turns(settings, request.conversation_id, finding.order_id, finding.line_no)
        if not rows:
            return None
        turns = [ChatTurn(**row) for row in rows]

    conversation_id = request.conversation_id or uuid4()
    reply = answer_chat(finding, request.question, recent_history(turns), conversation_id)

    # * Save only after the model answered: a failed call leaves nothing behind.
    save_chat_turn(
        settings, conversation_id, finding.order_id, finding.line_no, request.question, reply.model_dump_json(),
    )
    return reply


def latest_conversation(order_id: str, line_no: int) -> ConversationResponse:
    """The newest conversation about one line, with every exchange."""
    settings = get_settings()
    conversation_id = fetch_latest_conversation_id(settings, order_id, line_no)
    if conversation_id is None:
        return ConversationResponse(conversation_id=None, turns=[])
    rows = fetch_chat_turns(settings, conversation_id, order_id, line_no)
    return ConversationResponse(conversation_id=conversation_id, turns=[ChatTurn(**row) for row in rows])