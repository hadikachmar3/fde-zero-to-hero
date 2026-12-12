from pathlib import Path

import numpy as np
from dotenv import load_dotenv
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
    output_dimensionality=768
)

vectors = embeddings.embed_documents(["search_document: " + text for text in texts])
Logger.section("VECTORS")
Logger.info(f"Texts: {len(texts)}  Vectors: {len(vectors)}  Numbers per vector: {len(vectors[0])}")
Logger.info(f"First numbers: {vectors[0][:5]}")


question = "Can I promise a delivery date for an order that is short?"
question_vector = embeddings.embed_query("search_query: " + question)

Logger.section("SCORES")
Logger.warning(question)
# * Compare the question with each text: higher score = closer meaning.
for text, vector in zip(texts, vectors):
    score = np.dot(question_vector, vector)
    Logger.success(f"{score:.3f} | {text}")