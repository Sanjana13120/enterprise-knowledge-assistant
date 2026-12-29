from functools import lru_cache
from langchain_ollama import ChatOllama
from app.core.config import settings

@lru_cache(maxsize=1)
def get_llm():
    return ChatOllama(
        model="qwen2.5:3b",
        temperature=0,
        base_url = settings.OLLAMA_BASE_URL,
        client_kwargs={"timeout":60}
    )