import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from logger import Logger
from pydantic import BaseModel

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

class NextSteps(BaseModel):
    summary: str
    next_steps: list[str]

structured_llm = llm.with_structured_output(NextSteps, method="json_schema")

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

chain = prompt | structured_llm

llm_answer = chain.invoke({"finding": finding, "procedure": procedure})

Logger.section("STRUCTURED ANSWER")
Logger.info(llm_answer.summary)
for step in llm_answer.next_steps:
    Logger.success(f"- {step}")
Logger.warning(f"Second step only: {llm_answer.next_steps[1]}")
Logger.section("AS JSON")
print(llm_answer.model_dump_json(indent=2))

