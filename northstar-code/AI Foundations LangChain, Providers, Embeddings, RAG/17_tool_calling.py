import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from logger import Logger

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


# * PART 1 · The simplest tool: multiply two numbers.
# * @tool turns a normal Python function into a tool. The docstring tells the model what it does.
@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers."""
    return a * b

@tool
def addition(a: int, b: int) -> int:
    """Addition two integers."""
    return a + b

math_model = llm.bind_tools([multiply, addition])
math_messages = [HumanMessage(content=" What is 12 plus 25? What is 12 multiplied by 25?")]

math_reply = math_model.invoke(math_messages)
math_messages.append(math_reply)
Logger.section("PART 1 · A SIMPLE TOOL")
Logger.info(math_reply.tool_calls)


Logger.section("Calling the tools")

tools = {"addition": addition, "multiply": multiply, }

for call in math_reply.tool_calls:
    tool_message = tools[call["name"]].invoke(call)
    Logger.info(f"Tool Message {tool_message}")
    math_messages.append(tool_message)
    
    
Logger.section("Model Section")
math_answer = math_model.invoke(math_messages)
Logger.success(f"Answer from LLM : {math_answer.text}")

