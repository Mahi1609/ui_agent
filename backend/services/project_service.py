# backend/services/project_service.py

import uuid
import json
from pathlib import Path

from config import WORKSPACE_DIR
from services.zip_service import ZipService


class ProjectService:

    @staticmethod
    def create_session(uploaded_zip_path: Path):
        session_id = f"session_{uuid.uuid4().hex[:8]}"
        session_dir = WORKSPACE_DIR / session_id

        original_dir = session_dir / "original"
        modified_dir = session_dir / "modified"
        preview_dir = session_dir / "preview"

        # Create directories
        original_dir.mkdir(parents=True, exist_ok=True)
        modified_dir.mkdir(parents=True, exist_ok=True)
        preview_dir.mkdir(parents=True, exist_ok=True)

        # Extract ZIP
        ZipService.extract_zip(uploaded_zip_path, original_dir)

        # Initial meta.json
        meta = {
            "session_id": session_id,
            "status": "uploaded",
            "instruction": None,
            "llm_provider": None,
            "analysis": None,
            "plan": None,
            "preview_url": None,
        }

        with open(session_dir / "meta.json", "w") as f:
            json.dump(meta, f, indent=2)

        return {
            "session_id": session_id,
            "session_path": session_dir,
        }

    @staticmethod
    def save_analysis(session_path: Path, analysis: dict):
        meta_file = session_path / "meta.json"

        if not meta_file.exists():
            raise FileNotFoundError("meta.json not found for session")

        with open(meta_file, "r") as f:
            meta = json.load(f)

        meta["analysis"] = analysis
        meta["status"] = "analyzed"

        with open(meta_file, "w") as f:
            json.dump(meta, f, indent=2)

    @staticmethod
    def save_plan(session_path, plan: dict):
        meta_file = session_path / "meta.json"

        with open(meta_file, "r") as f:
            meta = json.load(f)

        meta["plan"] = plan
        meta["status"] = "planned"

        with open(meta_file, "w") as f:
            json.dump(meta, f, indent=2)
    