import openai
from app.services.llm.provider import LLMProvider
from app.core.llm_config import llm_settings

class OpenAILLM(LLMProvider):
    """
    Unified HTTP implementation of the LLMProvider interface using the openai client.
    Because Mistral and local instances (like Ollama/vLLM) support the OpenAI API format,
    we can use a single client and just change the base_url and api_key.
    """

    def __init__(self):
        api_key = llm_settings.api_key
        if not api_key:
            raise ValueError(f"API Key is missing for provider {llm_settings.provider} in llm_config.json")
        
        # Initialize OpenAI client with dynamic base_url if provided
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
