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
    
    if provider_name == "openai" or provider_name == "mistral" or provider_name == "ollama":
        return OpenAILLM() # Our unified HTTP client can handle all OpenAI compatible endpoints

    
    elif provider_name == "mock":
        return MockLLM()
    else:
        # Fallback to mock if unknown
        return MockLLM()
