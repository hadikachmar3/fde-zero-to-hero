import os
from pathlib import Path
from pprint import pprint

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from logger import Logger

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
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

# * Four short Northstar procedures: the texts we want to search.
texts = [
    "Shortage handling: Ask the warehouse lead to confirm stock and reservations for the same SKU and warehouse.",
    "Delivery promises: Do not promise a delivery date for a short order line until the warehouse confirms.",
    "Transfer requests: Request a transfer from another warehouse only after its stock is confirmed.",
    "Internal planning: The warehouse planning code is INTERNAL-07. Managers only.",
]

embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2",
    output_dimensionality=768,
)

# * Same Gemini embeddings as 09_rag.py; the store keeps text + vector in memory.
# * InMemoryVectorStore compares vectors with cosine similarity.
vector_store = InMemoryVectorStore.from_texts(
    ["search_document: " + text for text in texts],
    embedding=embeddings,
)
# * A retriever: give it a question, get back the 2 closest texts.
retriever = vector_store.as_retriever(search_kwargs={"k": 2})


def as_search_query(question):
    # Keep the same query prefix used in 09_rag.py.
    return "search_query: " + question


def format_docs(docs):
    # Input: a list of Document objects. Output: one string for the prompt.
    passages = []
    for doc in docs:
        text = doc.page_content.removeprefix("search_document: ")
        passages.append(text)
    return "\n".join(passages)


system_message = (
    "Answer in one or two sentences using only the reference text. "
    "If it does not contain the answer, say you don't know."
)
human_message = "Reference text:\n{context}\nQuestion: {question}"
prompt = ChatPromptTemplate.from_messages(
    [("system", system_message), ("human", human_message)]
)

question = "Can I promise a delivery date for an order that is short?"

# * Expose the search call before hiding it inside the chain.
search_question = as_search_query(question)
Logger.section("RETRIEVER: SEARCH QUESTION -> DOCUMENT OBJECTS")
Logger.info(f"search_question: {search_question}")
# * Gemini embeds this query. The store compares vectors and returns the original texts.
docs = retriever.invoke(search_question)
Logger.info("docs:")
pprint(docs)

Logger.section("FORMAT_DOCS: DOCUMENT OBJECTS -> REFERENCE STRING")
context = format_docs(docs)
Logger.info(f"context:\n{context}")

# * These are the same three steps as the ordinary Python calls above.
# * Pipes CONNECT the steps. context_chain.invoke(question) would RUN them.
context_chain = as_search_query | retriever | format_docs
keep_question = RunnablePassthrough()
retrieve = RunnableParallel(
    context=context_chain,
    question=keep_question,
)

# * When invoked, the chain runs the retriever step and passes its Documents to format_docs.
# * retrieve produces {"context": reference_words, "question": original_question} for the prompt.
chain = retrieve | prompt | llm | StrOutputParser()

Logger.section("ANSWER")
answer = chain.invoke(question)
Logger.success(f"answer: {answer}")

chain_without_parser = retrieve | prompt | llm

Logger.section("ANSWER")
answer_without_parser = chain_without_parser.invoke(question)
Logger.success(f"Answer without parser: {answer_without_parser}")
