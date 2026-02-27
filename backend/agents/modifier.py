# backend/agents/modifier.py

import json
from llm.base import BaseLLM


class ModifierAgent:
    """
    Rewrites a full frontend component file
    based on Planner output.
    """

    def __init__(self, llm: BaseLLM):
        self.llm = llm

    def modify_file(
        self,
        file_path: str,
        original_code: str,
        plan: dict,
        analysis: dict,
    ) -> str:
        prompt = self._build_prompt(
            file_path=file_path,
            original_code=original_code,
            plan=plan,
            analysis=analysis,
        )

        response = self.llm.generate(prompt)

        if not response or not response.strip():
            raise ValueError("Modifier LLM returned empty output")

        return response.strip()

    # -------------------------
    # Prompt
    # -------------------------
    def _build_prompt(
        self,
        file_path: str,
        original_code: str,
        plan: dict,
        analysis: dict,
    ) -> str:
        return f"""
You are a STRICT frontend code modification agent.

RULES:
- Rewrite the FULL file
- Do NOT explain anything
- Do NOT include markdown
- Do NOT add comments outside code
- Output ONLY valid source code
- Preserve imports unless unnecessary
- Follow project styling (Tailwind / CSS)
- Apply ONLY the requested changes

File path:
{file_path}

Planner instructions:
{json.dumps(plan, indent=2)}

Project context:
{json.dumps(analysis, indent=2)}

Original file content:
--------------------
{original_code}
--------------------

Return the FULL updated file content.
"""