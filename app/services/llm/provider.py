from abc import ABC, abstractmethod
from typing import Dict, Any

class LLMProvider(ABC):
    """
    Abstract base class for all LLM providers.
    Ensures that any implementation has exactly the same interface.
    """
    
    @abstractmethod
    def generate_text(self, system_prompt: str, user_prompt: str, max_tokens: int, temperature: float) -> str:
        """
        Generate text from the LLM given a system prompt and a user prompt.

        Args:
            system_prompt (str): The instructions for the LLM behavior.
            user_prompt (str): The specific context and question/task.
            max_tokens (int): Maximum length of response.
            temperature (float): Generation temperature.

        Returns:
            str: The raw text response from the LLM.
        """
        pass
