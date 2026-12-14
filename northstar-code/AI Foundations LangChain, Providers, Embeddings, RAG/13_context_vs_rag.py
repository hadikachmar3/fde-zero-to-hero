import os
import time
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from logger import Logger

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

provider = os.environ["LLM_PROVIDER"]
model = os.environ["LLM_MODEL"]

if provider == "ollama":
    llm = init_chat_model(
        model,
        model_provider=provider,
        timeout=60,
        temperature=0,
        num_predict=300,
        reasoning=False,
    )
else:
    llm = init_chat_model(model, model_provider=provider, timeout=60, max_tokens=1000)

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "Answer in one or two sentences using only the reference text. If it does not contain the answer, say you don't know."),
        ("human", "Reference text:\n{context}\nQuestion: {question}"),
    ]
)
chain = prompt | llm

question = "Can I promise a delivery date for an order that is short?"


def ask(label, context):
    # * Same prompt, same model, same question: only the reference text changes.
    start = time.perf_counter()
    llm_answer = chain.invoke({"context": context, "question": question})
    seconds = time.perf_counter() - start
    tokens = llm_answer.usage_metadata  # * the model reports what it read and wrote
    Logger.section(label)
    Logger.warning(f"Input tokens: {tokens['input_tokens']}  Output tokens: {tokens['output_tokens']}  Time: {seconds:.1f} s")
    Logger.success(llm_answer.text)
    return tokens["input_tokens"]


# * Option 1 · Context window: put the whole document in the prompt. No search at all.
document_path = Path(__file__).resolve().parent / "docs" / "northstar-procedures.md"
document = document_path.read_text(encoding="utf-8")
whole_tokens = ask("WHOLE DOCUMENT IN THE PROMPT", document)

# * Option 2 · RAG: search the chunks saved in 05.11B, send only the 3 closest.
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2",
    output_dimensionality=768,
)
database = {
    "host": os.environ["POSTGRES_HOST"],
    "port": os.environ["POSTGRES_PORT"],
    "dbname": os.environ["POSTGRES_DB"],
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
}
sql_folder = Path(__file__).resolve().parent / "sql"
question_vector = embeddings.embed_query("search_query: " + question)
with psycopg.connect(**database) as connection, connection.cursor() as cursor:
    cursor.execute((sql_folder / "search_chunks.sql").read_text(encoding="utf-8"), (str(question_vector),))
    rows = cursor.fetchall()
context = "\n".join(content for _, content, _ in rows)
rag_tokens = ask("RAG: 3 RETRIEVED CHUNKS", context)

# * The difference grows with every document you add. RAG stays about the same size.
Logger.section("COMPARISON")
Logger.info(f"Whole document: {whole_tokens} input tokens  |  RAG: {rag_tokens} input tokens")
Logger.info(f"The whole document costs {whole_tokens / rag_tokens:.1f}x more tokens on every question.")
Logger.info(f"With 1,000 documents like this one: about {whole_tokens * 1000:,} tokens on every question: too big for most context windows, and paid every time.")
# ! Context window: simple, fine for one small document. RAG: needed when the documents grow, cheaper and faster per question.
