import os
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from logger import Logger

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
# * Four short Northstar procedures: the texts we want to search.
texts = [
    "Shortage handling: Ask the warehouse lead to confirm stock and reservations for the same SKU and warehouse.",
    "Delivery promises: Do not promise a delivery date for a short order line until the warehouse confirms.",
    "Transfer requests: Request a transfer from another warehouse only after its stock is confirmed.",
    "Internal planning: The warehouse planning code is INTERNAL-07. Managers only.",
]

# embeddings = OllamaEmbeddings(
#     model="nomic-embed-text:latest",
#     base_url="http://localhost:11434"
# )

embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2",
    # google_api_key=os.environ["GOOGLE_API_KEY"],
    output_dimensionality=768,
)

vectors = embeddings.embed_documents(["search_document: " + text for text in texts])
Logger.section("VECTORS")
Logger.info(
    f"Texts: {len(texts)}  Vectors: {len(vectors)}  Numbers per vector: {len(vectors[0])}"
)
Logger.info(f"First numbers: {vectors[0][:5]}")


question = "Can I promise a delivery date for an order that is short?"
question_vector = embeddings.embed_query("search_query: " + question)

Logger.section("SCORES")
Logger.warning(question)

scores = []
# * Compare the question with each text: higher score = closer meaning.
for text, vector in zip(texts, vectors):
    score = np.dot(question_vector, vector)
    scores.append(score)
    Logger.success(f"{score:.3f} | {text}")


best_index = int(np.argmax(scores))
context = texts[best_index]
Logger.section("RETRIEVED TEXT")
Logger.info(context)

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

# * The system message defines the task rules.
system_message = """You assist an order desk employee.
- Explain the supplied finding and suggest at most three next steps.
- Use only the supplied finding and company procedure.
- Keep the quantities unchanged; Python has already calculated them.
- Suggest what the employee should do; do not claim you contacted anyone or changed stock.
"""

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_message),
        ("human", "Reference Text: {context}\nQuestion:\n{question}"),
    ]
)

chain = prompt | llm


llm_answer = chain.invoke({"context": context, "question": question})
Logger.section("ANSWER")
Logger.success(llm_answer.text)

