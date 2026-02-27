# backend/llm/groq_client.py

import requests
from llm.base import BaseLLM
from config import GROQ_API_KEY, GROQ_DEFAULT_MODEL


class GroqClient(BaseLLM):
    """
    Groq LLM client (OpenAI-compatible Chat API).
    """

    def __init__(self, model: str = GROQ_DEFAULT_MODEL):
        if not GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY is not set")

        self.model = model
        self.api_key = GROQ_API_KEY
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"

    def generate(self, prompt: str) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a precise UI planning agent. Output JSON only.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "temperature": 0.2,
        }

        response = requests.post(
            self.base_url, headers=headers, json=payload, timeout=60
        )

        if response.status_code != 200:
            raise RuntimeError(
                f"Groq error {response.status_code}: {response.text}"
            )

        data = response.json()

        try:
            return data["choices"][0]["message"]["content"].strip()
        except Exception:
            raise RuntimeError("Invalid response from Groq")