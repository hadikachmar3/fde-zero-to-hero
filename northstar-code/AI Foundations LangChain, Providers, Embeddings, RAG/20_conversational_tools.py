import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from logger import Logger
from pydantic import BaseModel, Field

# * The model comes from northstar-code/.env, with the settings of each provider (05.07B).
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


# * The questions first: what we want the agent to answer, and its rules.
system_message = (
    "You help the Northstar order desk. "
    "Use get_stock for stock numbers and search_procedures for rules and what to do. "
    "Search for one topic at a time. If the results do not contain the answer, search again with other words. "
    "Take every fact from the tool results. If they do not contain the answer, say you don't know. "
    "For a greeting or thanks, answer without tools."
)

questions = [
    # * 1 · Nothing to look up.
    "Good morning! Thanks for your help yesterday.",
    # * 2 · One search is enough.
    "Can I promise a delivery date for an order that is short?",
    # * 3 · Two problems in one message: one search for each.
    ("The warehouse reported damaged BR-22 units, and since yesterday nobody there answers me. "
    "What should I do about both problems?"),
    # * 4 · Stock and procedures, step by step.
    ("A customer needs 8 BR-22 from EAST. Do we have enough there? "
    "If not, does WEST have the missing units, and how long does a transfer take?"),
    "What did we discuss ?",
]


# * The same PostgreSQL settings as 05.11A.
database = {
    "host": os.environ["POSTGRES_HOST"],
    "port": os.environ["POSTGRES_PORT"],
    "dbname": os.environ["POSTGRES_DB"],
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
}
sql_folder = Path(__file__).resolve().parent / "sql"


# * What the model must send to the tool: Pydantic checks it before the function runs.
class StockQuestion(BaseModel):
    sku: str = Field(description="The product code, for example BR-22.")
    warehouse: str = Field(description="EAST or WEST.")


# * @tool turns a normal Python function into a tool the model can ask for.
# * The docstring tells the model what the tool does.
@tool(args_schema=StockQuestion)
def get_stock(sku: str, warehouse: str) -> dict:
    """Look up the available stock of one product in one Northstar warehouse."""
    # * The real stock table from chapter 3: inventory_records, in the same PostgreSQL.
    with psycopg.connect(**database) as connection, connection.cursor() as cursor:
        cursor.execute((sql_folder / "get_stock.sql").read_text(encoding="utf-8"), (sku.upper(), warehouse.upper()))
        row = cursor.fetchone()
    if row is None:
        return {"sku": sku, "warehouse": warehouse, "found": False, "available": None}
    on_hand, reserved = row
    # * A missing number stays unknown, like in the dashboard: never guess.
    available = on_hand - reserved if on_hand is not None and reserved is not None else None
    return {"sku": sku, "warehouse": warehouse, "found": True,
            "on_hand": on_hand, "reserved": reserved, "available": available}


# * The search from 05.11D: the 12 procedure chunks saved in PostgreSQL by 05.11B.
embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-2", output_dimensionality=768)


class SearchQuestion(BaseModel):
    question: str = Field(description="One short, complete question about one topic.")


# * New: the search is a tool now, so the model decides when to search and what to search for.
@tool(args_schema=SearchQuestion)
def search_procedures(question: str) -> str:
    """Search the Northstar order desk procedures: what the rules say and what the order desk should do."""
    question_vector = embeddings.embed_query("search_query: " + question)
    with psycopg.connect(**database) as connection, connection.cursor() as cursor:
        cursor.execute((sql_folder / "search_chunks.sql").read_text(encoding="utf-8"), (str(question_vector),))
        rows = cursor.fetchall()
    for source, _, distance in rows:
        Logger.info(f"{distance:.3f} | {source}")
    return "\n".join(content for _, content, _ in rows)


# * Python's list of allowed tools: the model can only use these.
tools = {"get_stock": get_stock, "search_procedures": search_procedures}
tool_model = llm.bind_tools(list(tools.values()))


# questions = [
#     # * 1 · Nothing to look up.
#     "Good morning! Thanks for your help yesterday.",
#     # * 2 · One search is enough.
#     "Can I promise a delivery date for an order that is short?",
#     # * 3 · Two problems in one message: one search for each.
#     ("The warehouse reported damaged BR-22 units, and since yesterday nobody there answers me. "
#     "What should I do about both problems?"),
#     # * 4 · Stock and procedures, step by step.
#     ("A customer needs 8 BR-22 from EAST. Do we have enough there? "
#     "If not, does WEST have the missing units, and how long does a transfer take?"),
# ]

messages = [SystemMessage(content=system_message)]
    
    
for question in questions:
    Logger.section(question)
    messages.append(HumanMessage(content=question))
    for round_number in range(1, 6):
        # * Ask the model; it either answers or requests tools.
        reply = tool_model.invoke(messages)
        messages.append(reply)
        if not reply.tool_calls:
            Logger.success(reply.text)
            break
        for call in reply.tool_calls:
            Logger.warning(f"Round {round_number}: {call['name']} {call['args']}")
            # * Python decides what runs: only the tools in our list.
            if call["name"] not in tools:
                raise ValueError(f"Tool not allowed: {call['name']}")
            result = tools[call["name"]].invoke(call["args"])
            # * tool_call_id links the result to the request it answers.
            messages.append(ToolMessage(content=json.dumps(result), tool_call_id=call["id"]))
    else:
        # * Stop after five rounds so the model can never loop forever.
        raise RuntimeError("No final answer after five rounds.")
