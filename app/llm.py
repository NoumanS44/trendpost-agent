import os
from app.core.config import settings


def get_llm(tier: str = "main", temperature: float | None = None):
    """tier: 'fast' (assess/critic) ya 'main' (writer)"""
    cfg = settings["llm"]
    model = cfg["fast_model"] if tier == "fast" else cfg["main_model"]
    temp = cfg.get("temperature", 0.0) if temperature is None else temperature

    if cfg["provider"] == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=model,
            temperature=temp,
            api_key=os.getenv("GROQ_API_KEY"),
            max_retries=3,
        )
    raise ValueError(f"Unknown LLM provider: {cfg['provider']}")