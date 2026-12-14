import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from logger import Logger

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# * Same Gemini model as 05.11B: the question must be embedded like the saved chunks.
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2",
    output_dimensionality=768,
)

provider = os.environ["LLM_PROVIDER"]
model = os.environ["LLM_MODEL"]

if provider == "ollama":
    llm = init_chat_model(
        model,
        model_provider=provider,
        timeout=30,
        temperature=0,
        num_predict=300,
        reasoning=False,
    )
else:
    llm = init_chat_model(model, model_provider=provider, timeout=30, max_tokens=1000)

database = {
    "host": os.environ["POSTGRES_HOST"],
    "port": os.environ["POSTGRES_PORT"],
    "dbname": os.environ["POSTGRES_DB"],
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
}
sql_folder = Path(__file__).resolve().parent / "sql"

def search(question):
    question_vector = embeddings.embed_query("search_query: " + question)
    with psycopg.connect(**database) as connection, connection.cursor() as cursor:
        cursor.execute((sql_folder / "search_chunks.sql").read_text(encoding="utf-8"), (str(question_vector),))
        rows = cursor.fetchall()
    for source, _, distance in rows:
        Logger.info(f"{distance:.3f} | {source}")
    return "\n".join(content for _, content, _ in rows)


message = (
    "hi, what a day... first two damaged boxes, then a customer cancelled, now the manager wants a report. "
    "anyway, how many days until the units from WEST get here?"
)

# * 1 · Search with the message as it is: the side stories are part of the vector too.
Logger.section("SEARCH WITH THE ORIGINAL MESSAGE")
Logger.warning(message)
search(message)

# * 2 · Rewrite: the model turns the message into one clear search question. It does not answer.
rewrite_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", ("Rewrite the employee's message as one short, clear search question about Northstar's order desk procedures. "
         "Keep only what the employee wants to know. Remove greetings, feelings, typos and side stories. "
         "Do not answer it. Return only the question.")),
        ("human", "{question}"),
    ]
)

rewrite_chain = rewrite_prompt | llm | StrOutputParser()

search_question = rewrite_chain.invoke({"question": message}).strip()

Logger.section("SEARCH WITH THE REWRITTEN QUESTION")
Logger.warning(search_question)

context = search(search_question)

answer_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "Answer in one or two sentences using only the reference text. If it does not contain the answer, say you don't know."),
        ("human", "Reference text:\n{context}\nQuestion: {question}"),
    ]
)

answer_chain = answer_prompt | llm

llm_answer = answer_chain.invoke({"context": context ,"question": message})

Logger.section("ANSWER")
Logger.success(llm_answer.text)