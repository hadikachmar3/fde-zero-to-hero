import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_ollama import ChatOllama
from logger import Logger

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


# * Four short Northstar procedures: the texts we want to search.
texts = [
    "Shortage handling: Ask the warehouse lead to confirm stock and reservations for the same SKU and warehouse.",
    "Delivery promises: Do not promise a delivery date for a short order line until the warehouse confirms.",
    "Transfer requests: Request a transfer from another warehouse only after its stock is confirmed.",
    "Internal planning: The warehouse planning code is INTERNAL-07. Managers only.",
]

embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2",
    # google_api_key=os.environ["GOOGLE_API_KEY"],
    # output_dimensionality=768,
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
    cursor.execute("DROP TABLE IF EXISTS procedure_chunks")
    cursor.execute((sql_folder / "create_table.sql").read_text(encoding="utf-8"))
    cursor.execute("DELETE FROM procedure_chunks")
    for text, vector in zip(texts, vectors):
        cursor.execute(
            (sql_folder / "insert_chunk.sql").read_text(encoding="utf-8"),
            (text.split(":")[0], text, str(vector)),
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
