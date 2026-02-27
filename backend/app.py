# backend/app.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import (
    APP_NAME,
    APP_VERSION,
    DEBUG,
)

# API routers
from api.upload import router as upload_router
from api.preview import router as preview_router
from api.approve import router as approve_router
from api.health import router as health_router
from api.plan import router as plan_router
from api.modify import router as modify_router

# -------------------------
# App Initialization
# -------------------------
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    debug=DEBUG,
)

# -------------------------
# CORS (Frontend Integration)
# -------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------
# Register Routes
# -------------------------
app.include_router(health_router, prefix="/api")
app.include_router(upload_router, prefix="/api")
app.include_router(preview_router, prefix="/api")
app.include_router(approve_router, prefix="/api")
app.include_router(plan_router, prefix="/api")
app.include_router(modify_router, prefix="/api")

# -------------------------
# Root Endpoint
# -------------------------
@app.get("/")
def root():
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "status": "running"
    }

# -------------------------
# Global Exception Handler
# -------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": str(exc),
        },
    )