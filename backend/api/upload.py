from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pathlib import Path
import shutil
import tempfile
import json

from services.zip_service import ZipService
from services.project_service import ProjectService
from agents.analyzer import ProjectAnalyzer

router = APIRouter()


@router.post("/upload")
async def upload_project(
    file: UploadFile = File(...),
    instruction: str = Form(...),
    llm_provider: str = Form("ollama"),
):
    try:
        # 1. Validate ZIP
        ZipService.validate_zip(file.filename)

        # 2. Save ZIP to temp (cross-platform)
        temp_dir = Path(tempfile.gettempdir())
        temp_zip_path = temp_dir / file.filename

        with open(temp_zip_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 3. Create session
        session = ProjectService.create_session(temp_zip_path)
        session_id = session["session_id"]
        session_path = session["session_path"]

        meta_file = session_path / "meta.json"

        # 4. Run analyzer
        analyzer = ProjectAnalyzer(session_path / "original")
        analysis = analyzer.analyze()

        # 5. Persist EVERYTHING needed downstream
        with open(meta_file, "r") as f:
            meta = json.load(f)

        meta["instruction"] = instruction
        meta["llm_provider"] = llm_provider
        meta["analysis"] = analysis
        meta["status"] = "analyzed"

        with open(meta_file, "w") as f:
            json.dump(meta, f, indent=2)

        return {
            "message": "Project uploaded and analyzed successfully",
            "session_id": session_id,
            "llm_provider": llm_provider,
            "instruction": instruction,
            "analysis": analysis,
        }

    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"error": str(e)},
        )