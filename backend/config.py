# backend/config.py
from dotenv import load_dotenv
load_dotenv()
import os
from pathlib import Path

# -------------------------
# Base Paths
# -------------------------
BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR / "workspace" / "sessions"
LOG_DIR = BASE_DIR / "logs"

# Ensure runtime directories exist
WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------
# Server Config
# -------------------------
APP_NAME = "UI Modification Agent"
APP_VERSION = "0.1.0"
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))

# -------------------------
# LLM Configuration
# -------------------------
DEFAULT_LLM_PROVIDER = os.getenv("DEFAULT_LLM_PROVIDER", "ollama")

# Ollama
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_DEFAULT_MODEL = os.getenv("OLLAMA_DEFAULT_MODEL", "deepseek-coder")

# Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_DEFAULT_MODEL = os.getenv("GROQ_DEFAULT_MODEL", "llama3-70b-8192")

# -------------------------
# Preview Config
# -------------------------
PREVIEW_PORT_RANGE_START = 5100
PREVIEW_PORT_RANGE_END = 5200
PREVIEW_TIMEOUT_SECONDS = 600  # auto-kill preview after 10 mins

# -------------------------
# Security / Limits
# -------------------------
MAX_UPLOAD_SIZE_MB = 50
ALLOWED_EXTENSIONS = {".zip"}