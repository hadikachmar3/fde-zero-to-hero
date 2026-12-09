import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from logger import Logger

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
provider = os.environ["LLM_PROVIDER"]
model = os.environ["LLM_MODEL"]

if provider == "ollama":
    settings = {"temperature": 0, "num_predict": 300, "reasoning": False}
else:
    settings = {"max_tokens": 1000}
    
llm = init_chat_model(
    model= model,
    model_provider= provider,
    timeout= 30,
    **settings
    
    # api_key = os.environ.get("ANTHROPIC_API_KEY"),
)

print("Provider:", provider, "| Model:", model)


# llm = ChatOllama(
#     model="gemma4:latest",
#     base_url="http://localhost:11434",
#     temperature=0,
#     max_tokens=300,
#     client_kwargs={"timeout": 30},
#     reasoning=False,
# )

# * The system message defines the task rules.
system_message = "answer any questions the user ask"
# system_message = """You assist an order desk employee.
# - Explain the supplied finding and suggest at most three next steps.
# - Use only the supplied finding and company procedure.
# - Keep the quantities unchanged; Python has already calculated them.
# - Suggest what the employee should do; do not claim you contacted anyone or changed stock.
# """

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_message),
        MessagesPlaceholder("history"),
        ("human", "Finding: {finding}\nCompany procedure:\n{procedure}\nQuestion:\n{question}"),
    ]
)


# * Stock-check result supplied to AI: product BR-22 needs 8 units, has 3 available, and is 5 short.
finding = "SKU BR-22: 8 requested, 3 available, 5 short."
# * Company reference text tells the employee what to do about the finding.
procedure = """When stock is short:
- Ask the warehouse lead to confirm stock and reservations.
- Ask about replenishment or transfer options.
- Wait for confirmation before promising a delivery date.
"""

chain = prompt | llm

# * The conversation so far: empty at the start.
history = []

question = "What is AI?"
Logger.section("FIRST QUESTION")
Logger.info(question)
llm_answer = chain.invoke({"history": history, "finding": finding, "procedure": procedure, "question": question})
Logger.success(f"First Answer: {llm_answer.text}")

history.append(HumanMessage(question))
history.append(llm_answer)

follow_up = "What did we discuss before"
Logger.section("Second QUESTION")
Logger.info(follow_up)
llm_answer = chain.invoke({"history": history, "finding": finding, "procedure": procedure, "question": follow_up})
Logger.success(f"Second Answer: {llm_answer.text}")

history.append(HumanMessage(follow_up))
history.append(llm_answer)

Logger.warning(f"Messages in history: {len(history)}")
Logger.warning(f"Conversation history: {history}")

