# backend/api/plan.py

from fastapi import APIRouter, HTTPException
from pathlib import Path
import json

from agents.planner import PlannerAgent
from llm.ollama_client import OllamaClient
from llm.groq_client import GroqClient
from config import WORKSPACE_DIR

router = APIRouter()


@router.post("/plan")
def generate_plan(session_id: str):
    session_path = WORKSPACE_DIR / session_id
    meta_file = session_path / "meta.json"

    if not meta_file.exists():
        raise HTTPException(status_code=404, detail="Session not found")

    # -------------------------
    # Load meta.json
    # -------------------------
    with open(meta_file, "r") as f:
        meta = json.load(f)

    analysis = meta.get("analysis")
    instruction = meta.get("instruction")
    llm_provider = meta.get("llm_provider", "ollama")

    if not analysis or not instruction:
        raise HTTPException(
            status_code=400,
            detail="Session missing analysis or instruction",
        )

    # -------------------------
    # Select LLM
    # -------------------------
    if llm_provider == "ollama":
        llm = OllamaClient()
    elif llm_provider == "groq":
        llm = GroqClient()
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported LLM provider: {llm_provider}",
        )

    # -------------------------
    # Run Planner Agent
    # -------------------------
    planner = PlannerAgent(llm)
    plan = planner.create_plan(instruction, analysis)

    # -------------------------
    # Save plan to meta.json
    # -------------------------
    meta["plan"] = plan
    meta["status"] = "planned"

    with open(meta_file, "w") as f:
        json.dump(meta, f, indent=2)

    return {
        "message": "Plan generated successfully",
        "session_id": session_id,
        "plan": plan,
    }