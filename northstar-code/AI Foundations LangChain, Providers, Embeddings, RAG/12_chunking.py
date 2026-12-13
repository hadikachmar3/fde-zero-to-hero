import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_ollama import ChatOllama
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)
from logger import Logger

load_dotenv(Path(__file__).resolve().parent.parent / ".env")



# * 1 · Load: a real document instead of four sentences typed in the code.
document_path = Path(__file__).resolve().parent / "docs" / "northstar-procedures.md"
document = document_path.read_text(encoding="utf-8")
Logger.section("DOCUMENT")
Logger.info(f"{document_path.name}: {len(document)} characters")

# * 2 · Split by heading: each "## Section" becomes one piece, and its title goes into metadata.
header_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[("##", "section")])
sections = header_splitter.split_text(document)

# * 3 · Then cap the size: a long section is cut into chunks of at most 300 characters.
# * chunk_overlap repeats the last 50 characters, so a sentence cut in two still has its context.
chunk_splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
chunks = chunk_splitter.split_documents(sections)

Logger.section("CHUNKS")
Logger.info(f"Sections: {len(sections)}  Chunks: {len(chunks)}")
for number, chunk in enumerate(chunks[:3], start=1):
    Logger.warning(f"Chunk {number} | metadata: {chunk.metadata} | {len(chunk.page_content)} characters")
    Logger.info(chunk.page_content)

# * Each chunk keeps where it came from: its section name, plus a number to keep sources unique.
sources = []
counts = {}
for chunk in chunks:
    section = chunk.metadata.get("section", "Introduction")
    counts[section] = counts.get(section, 0) + 1
    sources.append(f"{section} ({counts[section]})")
texts = [f"{chunk.metadata.get('section', 'Introduction')}: {chunk.page_content}" for chunk in chunks]


embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2",
    # google_api_key=os.environ["GOOGLE_API_KEY"],
    output_dimensionality=768,
)

vectors = embeddings.embed_documents(["search_document: " + text for text in texts])

database = {
    "host": os.environ["POSTGRES_HOST"],
    "port": os.environ["POSTGRES_PORT"],
    "dbname": os.environ["POSTGRES_DB"],
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
}
sql_folder = Path(__file__).resolve().parent / "sql"

# * Save: one row per procedure, with its name, its text and its vector.
with psycopg.connect(**database) as connection, connection.cursor() as cursor:
    cursor.execute((sql_folder / "create_table.sql").read_text(encoding="utf-8"))
    cursor.execute("DELETE FROM procedure_chunks")
    for source, text, vector in zip(sources, texts, vectors):
        cursor.execute(
            (sql_folder / "insert_chunk.sql").read_text(encoding="utf-8"),
            (source, text, str(vector)),
        )
Logger.section("SAVED IN POSTGRESQL")
Logger.info(f"Saved procedures: {len(texts)}")

question = "Can I promise a delivery date for an order that is short?"
question_vector = embeddings.embed_query("search_query: " + question)

# * Retrieve: PostgreSQL finds the closest texts, smallest distance first.
with psycopg.connect(**database) as connection, connection.cursor() as cursor:
    cursor.execute((sql_folder / "search_chunks.sql").read_text(encoding="utf-8"), (str(question_vector),))
    rows = cursor.fetchall()
    
    
Logger.section("CLOSEST PROCEDURES")
Logger.warning(question)
for source, content, distance in rows:
    Logger.success(f"{distance:.3f} | {source}")
context = "\n".join(content for _, content, _ in rows)

# * Generate: the model answers from the retrieved texts only.
llm = ChatOllama(
    model="gemma4:latest",
    base_url="http://localhost:11434",
    temperature=0,
    max_tokens=300,
    client_kwargs={"timeout": 30},
    reasoning=False,
)

# * The retrieved text goes into the prompt as the only reference.
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "Answer in one or two sentences using only the reference text. If it does not contain the answer, say you don't know."),
        ("human", "Reference text:\n{context}\nQuestion: {question}"),
    ]
)
chain = prompt | llm

llm_answer = chain.invoke({"context": context, "question": question})
Logger.section("ANSWER")
Logger.success(llm_answer.text)
