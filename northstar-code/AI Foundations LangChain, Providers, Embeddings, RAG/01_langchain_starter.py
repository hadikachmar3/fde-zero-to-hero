from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="gemma4:latest",
    base_url="http://localhost:11434",
    temperature=0,
    max_tokens=300,
    client_kwargs={"timeout": 30},
    reasoning=False
)

system_prompt = "You are a helpful assistant that answers questions about AI. If the user asks a question that is not about AI, politely inform them that you can only answer questions about AI."


llm_answer = llm.invoke(system_prompt + "User question : What is AI?")

print(llm_answer.text)
