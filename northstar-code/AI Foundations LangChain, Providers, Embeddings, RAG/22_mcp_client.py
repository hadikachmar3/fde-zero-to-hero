import asyncio
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.stderr = sys.__stderr__

from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from logger import Logger

# * The model comes from northstar-code/.env, with the settings of each provider (05.07B).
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
    llm = init_chat_model(model, model_provider=provider, timeout=30, max_tokens=1000)

system_message = (
    "You help the Northstar order desk. "
    "Use the tools for every order and stock number, and take every fact from their results."
)

questions = [
    "Which open order lines are short right now?",
    "Why is order 1058 line 1 short? Give the numbers.",
    "Which order lines need review, and why?",
]

# * The server we built in 08A.01. The client starts it like we do: python -m app.mcp_server, from the backend folder.
backend = Path(__file__).resolve().parent.parent / "backend"

client = MultiServerMCPClient(
    {
        "northstar": {
            "transport": "stdio",
            "command": sys.executable,
            "args": ["-m", "app.mcp_server"],
            "cwd": str(backend),
        }
    }
)



async def main():
    # * New: we don't write the tools here. We ask the server which tools it has.
    tools = await client.get_tools()
    for found in tools:
        Logger.info(f"Tool from the server: {found.name} | {found.description}")

    # * The same create_agent as 05.13E, now with the server's tools.
    agent = create_agent(model=llm, tools=tools, system_prompt=system_message)

    for question in questions:
        Logger.section(question)
        result = await agent.ainvoke({"messages": [HumanMessage(content=question)]})
        for message in result["messages"]:
            if isinstance(message, AIMessage):
                for call in message.tool_calls:
                    Logger.warning(f"The agent used: {call['name']} {call['args']}")
        Logger.success(result["messages"][-1].text)


# * MCP talks to another program, so the code is async: asyncio.run starts it.
# asyncio.run(main())


with ThreadPoolExecutor() as pool:
    pool.submit(asyncio.run, main()).result()
