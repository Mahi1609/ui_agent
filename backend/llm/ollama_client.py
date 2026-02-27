# backend/llm/ollama_client.py

import requests
from llm.base import BaseLLM
from config import OLLAMA_BASE_URL, OLLAMA_DEFAULT_MODEL


class OllamaClient(BaseLLM):
    """
    Local Ollama LLM client.
    """

    def __init__(self, model: str = OLLAMA_DEFAULT_MODEL):
        self.model = model
        self.base_url = OLLAMA_BASE_URL.rstrip("/")

    def generate(self, prompt: str) -> str:
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        }

        response = requests.post(url, json=payload, timeout=800)

        if response.status_code != 200:
            raise RuntimeError(
                f"Ollama error {response.status_code}: {response.text}"
            )

        data = response.json()

        if "response" not in data:
            raise RuntimeError("Invalid response from Ollama")

        return data["response"].strip()