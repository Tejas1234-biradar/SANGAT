import openai
import os
from app.services.llm.provider import LLMProvider
from app.core.llm_config import llm_settings

class OpenAILLM(LLMProvider):
    """
    Unified HTTP implementation of the LLMProvider interface using the openai client.
    Because Mistral and local instances (like Ollama/vLLM) support the OpenAI API format,
    we can use a single client and just change the base_url and api_key.
    """

    import os

    def __init__(self):
        api_key = None

        # prefer direct key if present (optional)
        if getattr(llm_settings, "api_key", None):
            api_key = llm_settings.api_key

        # otherwise load from environment variable
        elif getattr(llm_settings, "api_key_env", None):
            api_key = os.getenv(llm_settings.api_key_env)

        if not api_key:
            raise ValueError(
                f"API Key missing for provider {llm_settings.provider}. "
                f"Set env var {llm_settings.api_key_env}"
            )

        client_args = {"api_key": api_key}

        if llm_settings.base_url:
            client_args["base_url"] = llm_settings.base_url

        self.client = openai.Client(**client_args)
        self.model = llm_settings.model_name

    def generate_text(self, system_prompt: str, user_prompt: str, max_tokens: int, temperature: float) -> str:
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            raise RuntimeError(f"OpenAI API call failed: {e}")
