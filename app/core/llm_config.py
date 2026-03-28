import os
import json
from pathlib import Path

# Path resolution is fine, just making sure it's absolute and clear
CONFIG_PATH = Path(__file__).resolve().parents[2] / "llm_config.json"

class LLMSettings:
    """
    Reads configuration from llm_config.json dynamically.
    """
    def __init__(self):
        self._load_config()

    def _load_config(self):
        if not CONFIG_PATH.exists():
            raise FileNotFoundError(f"LLM Configuration file not found at {CONFIG_PATH}")
        
        with open(CONFIG_PATH, 'r') as f:
            self.config_data = json.load(f)

    @property
    def provider(self) -> str:
        return self.config_data.get("active_provider", "mock")

    @property
    def active_provider_config(self) -> dict:
        return self.config_data.get("providers", {}).get(self.provider, {})

    @property
    def api_key(self) -> str:
        # Check env first for security, then fallback to JSON
        env_key = os.getenv(f"{self.provider.upper()}_API_KEY")
        if env_key:
            return env_key
        return self.active_provider_config.get("api_key", "")

    @property
    def base_url(self) -> str:
        return self.active_provider_config.get("base_url")

    @property
    def model_name(self) -> str:
        return self.active_provider_config.get("model", "gpt-4-turbo")

    @property
    def temperature(self) -> float:
        return float(self.config_data.get("generation", {}).get("temperature", 0.2))

    @property
    def max_tokens(self) -> int:
        return int(self.config_data.get("generation", {}).get("max_tokens", 1500))

# Singleton instance
llm_settings = LLMSettings()
