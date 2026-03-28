from langchain_core.prompts import ChatPromptTemplate
from app.core.llm_config import llm_settings
import os

# 🔥 Import correct providers
from langchain_mistralai import ChatMistralAI


class ExplanationService:
    def __init__(self):
        api_key = None

        if getattr(llm_settings, "api_key", None):
            api_key = llm_settings.api_key

        if not api_key:
            raise ValueError(
                f"API Key missing for provider {llm_settings.provider}. "
                f"Set env var {llm_settings.api_key_env}"
            )

        # ✅ Provider switch (THIS is the real fix)
        if llm_settings.provider.lower() == "mistral":
            self.llm = ChatMistralAI(
                api_key="26R4u4z31k3rxu3uuBj4gVPFpZniOR36",
                model="mistral-small",
                temperature=0.4
            )

        elif llm_settings.provider.lower() == "openai":
            self.llm = ChatOpenAI(
                api_key=api_key,
                model=llm_settings.model_name,
                temperature=0.3
            )

        else:
            raise ValueError(f"Unsupported LLM provider: {llm_settings.provider}")
            
        # Debugging
        self.prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "You are an expert Anti-Money Laundering (AML) analyst. "
                "Transform raw rule violations into a concise, professional explanation."
            ),
            (
                "user",
                "Explain why this transaction was flagged. Rules triggered: {raw_reasoning}"
            )
        ])

    def explain_flag(self, logged_reasoning: str) -> str:
        if not logged_reasoning or logged_reasoning == "Normal activity.":
            return "No suspicious activity detected."

        try:
            chain = self.prompt | self.llm
            response = chain.invoke({"raw_reasoning": logged_reasoning})
            return response.content.strip()

        except Exception as e:
            return f"Flagged due to: {logged_reasoning} (Explanation service error: {e})"


# Singleton
explanation_service = ExplanationService()