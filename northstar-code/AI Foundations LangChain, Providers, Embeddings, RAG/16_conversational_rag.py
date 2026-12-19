import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from logger import Logger

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# * Same Gemini model as 05.11A: the question must be embedded like the saved procedures.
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


# * Prepare once, ask many times: 05.11B already saved the chunks and their vectors.
# * Here we only search, with the same search() function as 05.11D.
def search(question):
    question_vector = embeddings.embed_query("search_query: " + question)
    with psycopg.connect(**database) as connection, connection.cursor() as cursor:
        cursor.execute((sql_folder / "search_chunks.sql").read_text(encoding="utf-8"), (str(question_vector),))
        rows = cursor.fetchall()
    for source, _, distance in rows:
        Logger.info(f"{distance:.3f} | {source}")
    return "\n".join(content for _, content, _ in rows)


# * The answer prompt now has room for the earlier conversation (05.05).
answer_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", ("Answer in one or two sentences using only the reference text. "
         "Use the conversation only to understand the question, not as facts. "
         "If the reference does not contain the answer, say you don't know.")),
        MessagesPlaceholder("history"),
        ("human", "Reference text:\n{context}\nQuestion: {question}"),
    ]
)
answer_chain = answer_prompt | llm

history = []

# * 1 · The first question: search, answer, remember.
question = "Can I promise a delivery date for an order that is short?"
Logger.section("FIRST QUESTION")
Logger.warning(question)
context = search(question)
llm_answer = answer_chain.invoke({"history": history, "context": context, "question": question})
Logger.success(llm_answer.text)

history.append(HumanMessage(question))
history.append(llm_answer)

# * 2 · The follow-up only makes sense with the conversation: "the missing units" of what?
follow_up = "OK. And what should I do to get the missing units?"

# * Searching with the follow-up as it is would find the wrong text.
# * So we rewrite it first, like in 05.11D. New here: the history tells the model what it refers to.
rewrite_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", ("Rewrite the latest question as one standalone search question about Northstar procedures. "
         "Use the conversation to resolve what it refers to. Do not answer it. Return only the question.")),
        MessagesPlaceholder("history"),
        ("human", "{question}"),
    ]
)
# * StrOutputParser (05.09C): we only need the rewritten question as plain text.
rewrite_chain = rewrite_prompt | llm | StrOutputParser()
search_question = rewrite_chain.invoke({"history": history, "question": follow_up}).strip()

Logger.section("FOLLOW-UP")
Logger.warning(follow_up)
Logger.info(f"Follow up question: {follow_up}")
Logger.info(f"Search question: {search_question}")

# * 3 · Search again with the rewritten question, then answer from the fresh text.
# * Tried in the video: the follow-up as it is finds the wrong chunks (Introduction first).
# context = search(follow_up)
context = search(search_question)
llm_answer = answer_chain.invoke({"history": history, "context": context, "question": follow_up})
Logger.success(llm_answer.text)
history.append(HumanMessage(follow_up))
history.append(llm_answer)

# * 4 · A question the procedures don't answer: search still returns the closest chunks,
# * but they are far away (bigger distances), and the model must say it doesn't know.
off_topic = "Who is the CEO of Northstar?"
Logger.section("NOT IN THE PROCEDURES")
Logger.warning(off_topic)
context = search(off_topic)
llm_answer = answer_chain.invoke({"history": history, "context": context, "question": off_topic})
Logger.success(llm_answer.text)

