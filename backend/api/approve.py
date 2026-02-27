from fastapi import APIRouter

router = APIRouter()

@router.post("/approve")
def approve_and_download():
    return {"message": "Approve endpoint (coming soon)"}