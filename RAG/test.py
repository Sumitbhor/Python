
from langchain_ollama import ChatOllama

# Connect to locally installed Qwen model
llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)
query= input("ask anything ? ")
# Send prompt
response = llm.invoke(
   query
)

# Display response
print(response.content)
