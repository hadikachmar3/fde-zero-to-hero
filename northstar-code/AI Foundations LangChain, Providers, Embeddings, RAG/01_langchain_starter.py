from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="gemma4:latest",
    base_url="http://localhost:11434",
    temperature=0,
    max_tokens=300,
    client_kwargs={"timeout": 30},
    reasoning=False
)

llm_answer = llm.invoke("What is the capital of France?")

print(llm_answer.text)
