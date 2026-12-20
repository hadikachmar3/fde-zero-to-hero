"""Ask the chat model to explain a finding. Python keeps the numbers; the model writes the words."""

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

from app.config import get_settings
from app.db import fetch_procedure
from app.schemas import AiExplanationResponse, InvestigationResponse, SuggestedNextSteps


def chat_model():
    """Create the model from .env, with the settings of each provider (05.07B)."""
    settings = get_settings()
    if settings.llm_provider == "ollama":
        return init_chat_model(
            settings.llm_model,
            model_provider="ollama",
            timeout=60,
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

def explain_finding(finding: InvestigationResponse) -> AiExplanationResponse:
    """Explain one finding with the Shortage handling procedure."""
    # * For now we choose the procedure ourselves. In 06.05 a search will choose it.
    # * Tried in the video: a section that doesn't exist ("AI") finds no chunks, so the model gets no procedure.
    # chunks = fetch_procedure(get_settings(), "AI")
    chunks = fetch_procedure(get_settings(), "Shortage handling")
    procedure = "\n".join(chunk["content"] for chunk in chunks)

    model = chat_model().with_structured_output(SuggestedNextSteps)
    chain = prompt | model
    # model_dump_json: the finding as JSON text, exactly the numbers the dashboard shows.
    answer = chain.invoke({"finding": finding.model_dump_json(), "procedure": procedure})
    return AiExplanationResponse(
        explanation=answer,
        sources=[chunk["source"] for chunk in chunks],
        model=get_settings().llm_model,
    )


