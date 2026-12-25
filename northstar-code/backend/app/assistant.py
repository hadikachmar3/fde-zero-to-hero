"""Ask the chat model to explain a finding. Python keeps the numbers; the model writes the words."""

from langchain.chat_models import init_chat_model
from langchain_core.exceptions import OutputParserException
from langchain_core.prompts import ChatPromptTemplate

from app.config import get_settings
from app.errors import ModelUnavailable
from app.knowledge import search_procedures
from app.schemas import AiExplanationResponse, InvestigationResponse, SuggestedNextSteps


def chat_model():
    """Create the model from .env, with the settings of each provider (05.07B)."""
    settings = get_settings()
    if settings.llm_provider == "ollama":
        return init_chat_model(
            settings.llm_model,
            model_provider="ollama",
            # timeout=60,
            client_kwargs={"timeout": 60},
            temperature=0,
            num_predict=500,
            reasoning=False,
            
        )
    return init_chat_model(
        settings.llm_model,
        model_provider=settings.llm_provider,
        timeout=60,
        max_tokens=1000,
        api_key=settings.anthropic_api_key,
    )

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", ("You help Northstar's order desk employee decide what to do next. "
         "Use only the finding and the procedure. Keep Python's numbers exactly as they are. "
         "If the finding is needs_review, the available and shortage numbers are unknown: say so. "
         "Answer in two or three short sentences.")),
        ("human", "Finding from Python:\n{finding}\n\nProcedure:\n{procedure}"),
    ]
)

# * Added in 06.05: Python writes the search question from the finding's state.
# * Plain words, without "Northstar" or "order desk": every chunk has them (05.11D).
def search_question(finding: InvestigationResponse) -> str:
    if finding.state == "shortage":
        return "What should I do when an order line is short and not enough stock is available?"
    if finding.state == "covered":
        return "What can I tell the customer when the full quantity is available?"
    return "What should I do when the stock numbers are missing or can't be trusted?"


# * Added in 06.05B: every call to the model goes through here.
def ask_model(chain, values: dict):
    """Run the chain. If the model doesn't answer, raise our own ModelUnavailable."""
    try:
        return chain.invoke(values)
    except OutputParserException:
        raise  # The model did answer, in the wrong format: the route sends 502.
    except Exception as error:
        raise ModelUnavailable from error



def explain_finding(finding: InvestigationResponse) -> AiExplanationResponse:
    """Explain one finding with the Shortage handling procedure."""
    # * For now we choose the procedure ourselves. In 06.05 a search will choose it.
    # * Tried in the video: a section that doesn't exist ("AI") finds no chunks, so the model gets no procedure.
    # chunks = fetch_procedure(get_settings(), "AI")
    # chunks = fetch_procedure(get_settings(), "Shortage handling")
    chunks = search_procedures(search_question(finding))
    procedure = "\n".join(chunk.content for chunk in chunks)

    model = chat_model().with_structured_output(SuggestedNextSteps)
    chain = prompt | model
    # model_dump_json: the finding as JSON text, exactly the numbers the dashboard shows.
    answer = ask_model(chain, {"finding": finding.model_dump_json(), "procedure": procedure})
    return AiExplanationResponse(
        explanation=answer,
        # sources=[chunk["source"] for chunk in chunks],
        sources=chunks,
        model=get_settings().llm_model,
    )


