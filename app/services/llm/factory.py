from app.core.llm_config import llm_settings
from app.services.llm.provider import LLMProvider
from app.services.llm.mock import MockLLM
from app.services.llm.openai import OpenAILLM

def get_llm_provider() -> LLMProvider:
    """
    Factory function to return the configured LLM provider.
    Reads from app.core.llm_config.
    """
    provider_name = llm_settings.provider.lower()
    
    if provider_name == "mock":
        return MockLLM()
    else:
        # Any other provider is assumed to be OpenAI-compatible (DeepSeek, Qwen, Ollama, etc.)
        return OpenAILLM()
