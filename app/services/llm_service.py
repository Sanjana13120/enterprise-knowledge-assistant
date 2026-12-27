from functools import lru_cache
from langchain_ollama import ChatOllama


@lru_cache(maxsize=1)
def get_llm():
    return ChatOllama(
        model="qwen2.5:3b",
        temperature=0,
        client_kwargs={"timeout":60}
    )