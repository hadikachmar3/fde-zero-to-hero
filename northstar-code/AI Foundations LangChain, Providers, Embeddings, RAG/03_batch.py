import os
import time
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
    temperature= 0 if provider == "ollama" else None,
    api_key = os.environ.get("ANTHROPIC_API_KEY"),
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
# Logger.section("STREAM")
# Logger.info(finding)

# for chunk in chain.stream({"finding": finding,  "procedure": procedure}):
#     print(chunk.text, end="", flush=True)
# print()

# * Batch Part
findings = [
    "SKU BR-22: 8 requested, 3 available, 5 short.",
    "SKU GX-10: 3 requested, 3 available, 0 short.",
    "SKU BR-22: 4 requested, 9 available, 0 short.",
    "SKU GX-10: 6 requested, 2 available, 4 short.",
]
inputs = [{"finding": f, "procedure": procedure} for f in findings]

# * For Loop section
start = time.perf_counter()

loop_answers = []
for one_input in inputs:
    loop_answers.append(chain.invoke(one_input))
    
Logger.section("FOR LOOP")
Logger.warning(f"{len(loop_answers)} answers in {time.perf_counter() - start:.1f} s")

# * Batch Loop section

start = time.perf_counter()

answers = chain.batch(inputs, config={"max_concurrency" : 4})

Logger.section("BATCH")
Logger.warning(f"{len(answers)} answers in {time.perf_counter() - start:.1f} s")

for f, answer in zip(findings, answers):
    Logger.info(f)
    Logger.success(answer.text+ "\n\n\n")
