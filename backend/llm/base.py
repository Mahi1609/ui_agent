# backend/llm/base.py

class BaseLLM:
    def generate(self, prompt: str) -> str:
        raise NotImplementedError("LLM must implement generate()")