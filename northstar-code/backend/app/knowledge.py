"""Northstar's procedures: create their embeddings and search them."""

# LangChain: the same Gemini embeddings as 05.08B, so questions and chunks are comparable.
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Local modules: settings, the SQL search, and the source model.
from app.config import get_settings
from app.db import search_procedure_chunks
from app.errors import SearchUnavailable
from app.schemas import ProcedureSource


# * Added in 06.07: one function for saving and for searching, so both use the same model and length (05.11E).
def procedure_embeddings() -> GoogleGenerativeAIEmbeddings:
    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-2",
        output_dimensionality=768,
        google_api_key=get_settings().google_api_key,
    )


def search_procedures(question: str) -> list[ProcedureSource]:
    """Embed the question, then let PostgreSQL find the three closest chunks."""
    settings = get_settings()
    try:
        embeddings = procedure_embeddings()
        # * The same "search_query: " prefix as 05.11A: the chunks were saved with "search_document: ".
        question_vector = embeddings.embed_query("search_query: " + question)
    except Exception as error:
        raise SearchUnavailable from error
    rows = search_procedure_chunks(settings, question_vector)
    return [ProcedureSource(**row) for row in rows]
