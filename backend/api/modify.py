# backend/api/modify.py

from fastapi import APIRouter, HTTPException
from pathlib import Path
import json

from config import WORKSPACE_DIR
from agents.modifier import ModifierAgent
from services.file_services import FileService
from llm.ollama_client import OllamaClient
from llm.groq_client import GroqClient

router = APIRouter()


@router.post("/modify")
def modify_project(session_id: str):
    session_path = WORKSPACE_DIR / session_id
    meta_file = session_path / "meta.json"

    if not meta_file.exists():
        raise HTTPException(status_code=404, detail="Session not found")

    with open(meta_file, "r") as f:
        meta = json.load(f)

    plan = meta.get("plan")
    analysis = meta.get("analysis")
    llm_provider = meta.get("llm_provider", "ollama")

    if not plan:
        raise HTTPException(status_code=400, detail="Plan not found")

    target_file = plan["target_component"]

    # original_file_path = session_path / "original" / target_file
    # modified_file_path = session_path / "modified" / target_file

    original_root=session_path / "original"

    original_file_path=FileService.find_file(original_root, target_file)

    relative_path=original_file_path.relative_to(original_root)
    modified_file_path=session_path / "modified" / relative_path

    # Select LLM
    if llm_provider == "ollama":
        llm = OllamaClient()
    elif llm_provider == "groq":
        llm = GroqClient()
    else:
        raise HTTPException(status_code=400, detail="Unsupported LLM provider")

    original_code = FileService.read_file(original_file_path)

    modifier = ModifierAgent(llm)

    modified_code = modifier.modify_file(
        file_path=target_file,
        original_code=original_code,
        plan=plan,
        analysis=analysis,
    )

    FileService.write_file(modified_file_path, modified_code)

    meta["status"] = "modified"
    meta["modified_files"] = [target_file]

    with open(meta_file, "w") as f:
        json.dump(meta, f, indent=2)

    return {
        "message": "File modified successfully",
        "session_id": session_id,
        "modified_file": target_file,
    }