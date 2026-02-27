# backend/api/preview.py

from fastapi import APIRouter, HTTPException
from pathlib import Path
import json
import subprocess
import time

from config import WORKSPACE_DIR
from services.preview_service import PreviewService

router = APIRouter()


@router.post("/preview")
def preview_project(session_id: str):
    session_path = WORKSPACE_DIR / session_id
    meta_file = session_path / "meta.json"

    # -------------------------
    # Validate session
    # -------------------------
    if not meta_file.exists():
        raise HTTPException(status_code=404, detail="Session not found")

    with open(meta_file, "r") as f:
        meta = json.load(f)

    if meta.get("status") not in ["modified", "preview_running"]:
        raise HTTPException(
            status_code=400,
            detail="Project must be modified before preview"
        )

    original_dir = session_path / "original"
    modified_dir = session_path / "modified"
    preview_dir = session_path / "preview"

    if not original_dir.exists():
        raise HTTPException(status_code=400, detail="Original project not found")

    if not modified_dir.exists():
        raise HTTPException(status_code=400, detail="Modified project not found")

    # -------------------------
    # Prepare preview directory
    # original → preview + overlay modified
    # -------------------------
    # Prepare preview
    PreviewService.prepare_preview(
        original_dir=original_dir,
        modified_dir=modified_dir,
        preview_dir=preview_dir
    )

    # Install deps at preview root
    try:
        PreviewService.install_dependencies(preview_dir)
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=500,
            detail=f"npm install failed:\n{e.stderr}"
        )

    # Start dev server
    process = PreviewService.start_dev_server(preview_dir)

    try:
        port = PreviewService.wait_for_dev_server(process)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Dev server failed to start:\n{str(e)}"
        )

    # -------------------------
    # Install dependencies
    # -------------------------
    try:
        PreviewService.install_dependencies(preview_dir)
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=500,
            detail=f"npm install failed:\nSTDOUT:\n{e.stdout}\n\nSTDERR:\n{e.stderr}"
        )

    # -------------------------
    # Start dev server
    # -------------------------
    port = PreviewService.get_free_port()
    process = PreviewService.start_dev_server(preview_dir)

    # Allow server time to boot
    time.sleep(4)

    # If process exited, surface error
    if process.poll() is not None:
        stderr = process.stderr.read()
        raise HTTPException(
            status_code=500,
            detail=f"Dev server failed to start:\n{stderr}"
        )

    # -------------------------
    # Persist preview state
    # -------------------------
    meta["status"] = "preview_running"
    meta["preview"] = {
        "port": port
    }

    with open(meta_file, "w") as f:
        json.dump(meta, f, indent=2)

    return {
        "message": "Preview started",
        "session_id": session_id,
        "preview_url": f"http://localhost:{port}"
    }