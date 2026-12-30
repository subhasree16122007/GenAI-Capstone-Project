"""
Configuration module for GenAI Study Assistant.

Loads environment variables safely from the project root `.env` file using
`python-dotenv` with an absolute path based on this module's directory.
Never hardcode, print, log, or expose API keys.
"""

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PROJECT_ROOT.parent
ENV_FILE = REPO_ROOT / ".env"

try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    load_dotenv = None  # type: ignore[assignment]
    DOTENV_AVAILABLE = False

PLACEHOLDER_API_KEYS = {
    "",
    "your_gemini_api_key_here",
    "YOUR_API_KEY",
    "replace_with_your_key",
}


def load_env_file(override: bool = False) -> bool:
    """
    Loads `.env` from the repository root using an absolute path so it works
    regardless of the terminal's current working directory.
    Returns True if the `.env` file exists and was passed to python-dotenv.
    """
    if not DOTENV_AVAILABLE or load_dotenv is None:
        return False
    if ENV_FILE.is_file():
        return bool(load_dotenv(dotenv_path=ENV_FILE, override=override))
    return False


# Load immediately on import
load_env_file(override=False)


def _read_int_env(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


@dataclass(frozen=True)
class AppConfig:
    """Centralized application settings loaded from environment variables."""

    app_name: str = "GenAI Study Assistant"
    app_subtitle: str = "Codomax Internship Module 06 — Capstone Project"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-4-hydrogen"
    embedding_model: str = "gemini-embedding-001"
    chroma_persist_dir: str = str(REPO_ROOT / "chroma_db")
    chunk_size: int = 800
    chunk_overlap: int = 150
    rag_top_k: int = 3
    max_memory_messages: int = 8

    @property
    def has_api_key(self) -> bool:
        """Returns True only when a non-placeholder API key is configured."""
        return self.gemini_api_key not in PLACEHOLDER_API_KEYS


def get_config(runtime_api_key: str = "", runtime_model: str = "") -> AppConfig:
    """
    Returns an AppConfig instance by loading `.env` from the project root and
    reading current environment variables dynamically (never caching stale empty
    values at import time).
    """
    load_env_file(override=False)

    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    key = runtime_api_key.strip() if runtime_api_key.strip() else env_key
    env_model = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen").strip() or "gemini-4-hydrogen"
    model = runtime_model.strip() if runtime_model.strip() else env_model

    return AppConfig(
        gemini_api_key=key,
        gemini_model=model,
        embedding_model=os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001").strip()
        or "gemini-embedding-001",
        chroma_persist_dir=os.getenv(
            "CHROMA_PERSIST_DIR", str(REPO_ROOT / "chroma_db")
        ).strip()
        or str(REPO_ROOT / "chroma_db"),
        chunk_size=_read_int_env("RAG_CHUNK_SIZE", 800),
        chunk_overlap=_read_int_env("RAG_CHUNK_OVERLAP", 150),
        rag_top_k=_read_int_env("RAG_TOP_K", 3),
        max_memory_messages=_read_int_env("MAX_MEMORY_MESSAGES", 8),
    )


SUPPORTED_MODELS = [
    "gemini-4-hydrogen",
    "gemini-3.5-flash-lite",
    "gemini-4-neon",
]
