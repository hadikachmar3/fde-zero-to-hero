"""Save Northstar's procedures in PostgreSQL: read the document, split it, embed the chunks, save them.
Run it again whenever the document changes.

Run from backend/:  python -m app.save_procedures"""

from pathlib import Path

# LangChain: the same two splitters as 05.11B.
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

from app.config import get_settings
from app.db import replace_procedure_chunks
from app.knowledge import procedure_embeddings

# backend/docs, next to the app folder.
DOCUMENT = Path(__file__).resolve().parents[1] / "docs" / "northstar-procedures.md"
def split_document(text: str) -> list[tuple[str, str]]:
    """Return (source, content) for each chunk, for example ("Delivery promises (1)", "...")."""
    # * First by heading, then at most 300 characters, exactly like 05.11B.
    sections = MarkdownHeaderTextSplitter(headers_to_split_on=[("##", "section")]).split_text(text)
    chunks = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50).split_documents(sections)

    result = []
    counts: dict[str, int] = {}
    for chunk in chunks:
        section = chunk.metadata.get("section", "Introduction")
        counts[section] = counts.get(section, 0) + 1
        result.append((f"{section} ({counts[section]})", f"{section}: {chunk.page_content}"))
    return result

def main() -> None:
    chunks = split_document(DOCUMENT.read_text(encoding="utf-8"))
    print(f"Read {DOCUMENT.name}: {len(chunks)} chunks")

    # * "search_document: " for the saved texts; the questions use "search_query: " (05.08B).
    vectors = procedure_embeddings().embed_documents(["search_document: " + content for _, content in chunks])

    # * Embed first, save after: if Gemini fails, the database hasn't changed.
    rows = [(source, content, str(vector)) for (source, content), vector in zip(chunks, vectors)]
    replace_procedure_chunks(get_settings(), rows)
    print(f"Saved {len(rows)} chunks in procedure_chunks")


if __name__ == "__main__":
    main()
