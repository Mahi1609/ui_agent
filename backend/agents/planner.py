# backend/agents/planner.py

import json
import re
from llm.base import BaseLLM


class PlannerAgent:
    """
    Converts user instruction + project analysis
    into a structured UI modification plan.
    """

    def __init__(self, llm: BaseLLM):
        self.llm = llm

    # -------------------------
    # Public API
    # -------------------------
    def create_plan(self, instruction: str, analysis: dict) -> dict:
        prompt = self._build_prompt(instruction, analysis)

        response = self.llm.generate(prompt)

        try:
            plan = self._parse_and_normalize(response)
            self._validate_plan(plan)
            return plan

        except Exception as first_error:
            # 🔁 Controlled single retry
            retry_prompt = prompt + """

RETRY RULES (MANDATORY):
- steps MUST be an array of STRINGS
- Provide at least 3 clear UI modification steps
- Do NOT remove required keys
- Do NOT return partial JSON
- Do NOT return empty steps
"""

            retry_response = self.llm.generate(retry_prompt)

            try:
                plan = self._parse_and_normalize(retry_response)
                self._validate_plan(plan)
                return plan
            except Exception:
                raise ValueError(
                    "Planner failed after retry.\n\n"
                    f"Initial error:\n{first_error}\n\n"
                    f"Retry response:\n{retry_response}"
                )

    # -------------------------
    # Prompt builder
    # -------------------------
    def _build_prompt(self, instruction: str, analysis: dict) -> str:
        return f"""
You are a STRICT UI PLANNING AGENT.

ABSOLUTE RULES:
- Output ONLY raw JSON
- No markdown
- No comments
- No explanations
- Steps must be an array of STRINGS
- Do NOT use nested objects inside steps
- Use DOUBLE QUOTES only
- Choose ONE component from possible_targets

User instruction:
{instruction}

Project analysis:
{json.dumps(analysis, indent=2)}

Return EXACTLY this JSON structure:

{{
  "intent": "ui_modification",
  "target_component": "<component filename only>",
  "confidence": 0.0,
  "reasoning": "<short sentence>",
  "steps": [
    "Step 1 description",
    "Step 2 description",
    "Step 3 description"
  ]
}}
"""

    # -------------------------
    # Parse + Normalize
    # -------------------------
    def _parse_and_normalize(self, response: str) -> dict:
        """
        Safely parse JSON and normalize steps.
        Handles minor LLM structural drift.
        """

        if not response or not response.strip():
            raise ValueError("LLM returned empty response")

        # Remove markdown fences if any
        response = re.sub(r"```json|```", "", response, flags=re.IGNORECASE).strip()

        # Extract JSON block
        start = response.find("{")
        end = response.rfind("}")
        if start == -1 or end == -1:
            raise ValueError(f"Could not extract JSON from:\n{response}")

        json_str = response[start:end + 1]

        plan = json.loads(json_str)

        # Normalize steps
        plan = self._normalize_steps(plan)

        return plan

    # -------------------------
    # Normalize Steps
    # -------------------------
    def _normalize_steps(self, plan: dict) -> dict:
        """
        Convert object-style steps into string steps.
        """

        steps = plan.get("steps")

        if not isinstance(steps, list):
            return plan

        normalized = []

        for step in steps:
            if isinstance(step, str):
                normalized.append(step.strip())

            elif isinstance(step, dict):
                # Convert object to readable string
                title = step.get("title") or step.get("step") or ""
                description = step.get("description") or ""
                combined = f"{title} {description}".strip()
                if combined:
                    normalized.append(combined)

        plan["steps"] = normalized
        return plan

    # -------------------------
    # Validation
    # -------------------------
    def _validate_plan(self, plan: dict):
        required_keys = {
            "intent",
            "target_component",
            "confidence",
            "reasoning",
            "steps",
        }

        # Missing keys
        missing = required_keys - plan.keys()
        if missing:
            raise ValueError(f"Planner output missing keys: {missing}")

        # Extra keys
        extra_keys = set(plan.keys()) - required_keys
        if extra_keys:
            raise ValueError(f"Planner returned unexpected keys: {extra_keys}")

        # Steps validation
        if not isinstance(plan["steps"], list) or not plan["steps"]:
            raise ValueError("steps must be a non-empty list of strings")

        if not all(isinstance(step, str) for step in plan["steps"]):
            raise ValueError("Each step must be a STRING")

        # Step quality
        for step in plan["steps"]:
            cleaned = step.strip().lower()
            if len(cleaned) < 15:
                raise ValueError(f"Planner step too short or vague: '{step}'")
            if cleaned.startswith("[") or cleaned.startswith("-"):
                raise ValueError(f"Planner step contains placeholder syntax: '{step}'")

        # Confidence validation
        if not isinstance(plan["confidence"], (int, float)):
            raise ValueError("confidence must be a number")

        if not (0 <= plan["confidence"] <= 1):
            raise ValueError("confidence must be between 0 and 1")