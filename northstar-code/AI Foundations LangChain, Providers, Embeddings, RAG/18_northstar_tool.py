import json
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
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


# * What the model must send to the tool: Pydantic checks it before the function runs.
class StockQuestion(BaseModel):
    sku: str = Field(description="The product code, for example BR-22.")
    warehouse: str = Field(description="EAST or WEST.")


# * Our tool
@tool(args_schema=StockQuestion)
def get_stock(sku: str, warehouse: str) -> dict:
    """Look up the available stock of one product in one Northstar warehouse."""
    # * Fixed rows instead of the database, to keep this first example small.
    stock = {("BR-22", "EAST"): 3, ("BR-22", "WEST"): 9, ("GX-10", "EAST"): 3}
    key = (sku.upper(), warehouse.upper())
    return {
        "sku": sku,
        "warehouse": warehouse,
        "available": stock.get(key),
        "found": key in stock,
    }


question = "What is AI?"
messages = [
    SystemMessage(
        content="Use get_stock for stock questions. Keep the quantities exactly as the tool returns them. Don't answer any unrelated question to northstart and the stocks"
    ),
    HumanMessage(content=question),
]

# * Tell the model which tools we have
tool_model = llm.bind_tools([get_stock])
reply = tool_model.invoke(messages)
# * Keep the request in the conversation: the model must see what it asked for.
messages.append(reply)

# * 1 · The model doesn't answer yet. It sends a request: which tool, with which values.
Logger.section("1 · THE MODEL ASKS FOR A TOOL")
Logger.warning(question)
Logger.info(f"Answer text: {reply.text!r}")

for call in reply.tool_calls:
    Logger.info(f"Tool : {call['name']}")
    Logger.info(f"Args : {call['args']}")
    Logger.info(f"ID   : {call['id']}")

for call in reply.tool_calls:
    if call["name"] != "get_stock":
        raise ValueError(f"Tool not allowed: {call['name']}")
    result = get_stock.invoke(call["args"])
    Logger.info(f"Result: {result}")

    tool_message = ToolMessage(content=json.dumps(result), tool_call_id=call["id"])
    messages.append(tool_message)
    Logger.info(f"Sent back for ID {tool_message.tool_call_id}: {tool_message.content}")
    
    
Logger.section("THE CONVERSATION NOW")
for message in messages:
    Logger.info(f"{message.type:>6} | {message.content or message.tool_calls}")
    

answer = llm.invoke(messages)
Logger.section("3 · THE ANSWER")
Logger.success(f"LLM Answer : {answer.text}")
