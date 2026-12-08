import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from logger import Logger

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
provider = os.environ["LLM_PROVIDER"]
model = os.environ["LLM_MODEL"]

llm = init_chat_model(
    model= model,
    model_provider= provider,
    timeout= 30,
    temperature= 0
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
system_message = """You assist an order desk employee.
- Explain the supplied finding and suggest at most three next steps.
- Use only the supplied finding and company procedure.
- Keep the quantities unchanged; Python has already calculated them.
- Suggest what the employee should do; do not claim you contacted anyone or changed stock.
"""

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_message),
        ("human", "Finding: {finding}\nCompany procedure:\n{procedure}"),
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
# * Streaming part
Logger.section("STREAM")
Logger.info(finding)

for chunk in chain.stream({"finding": finding,  "procedure": procedure}):
    print(chunk.text, end="", flush=True)
print()

# * Chain invoke Part
# llm_answer = chain.invoke({"finding": finding,  "procedure": procedure})
# Logger.section("SHORT ORDER LINE")
# Logger.info(finding)
# Logger.success(llm_answer.text)

# covered_finding = "SKU GX-10: 3 requested, 3 available, 0 short."
# llm_answer = chain.invoke({"finding": covered_finding,  "procedure": procedure})
# Logger.section("COVERED ORDER LINE")
# Logger.info(covered_finding)
# Logger.success(llm_answer.text)

# human_message = f"Finding: {finding}\nCompany procedure:\n{procedure}"
# messages = [("system", system_message), ("human", human_message)]

# llm_answer = llm.invoke(messages)

# print(llm_answer.text)
