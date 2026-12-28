"""Environment and runtime configuration for RoamWise AI."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)

PLACEHOLDER_KEYS = {
    "",
    "your_api_key_here",
    "YOUR_API_KEY",
    "changeme",
    "none",
}


@dataclass(frozen=True)
class AppConfig:
    """Immutable application configuration loaded from environment variables."""

    google_api_key: str
    use_vertex_ai: bool
    model_name: str
    db_path: Path
    exports_dir: Path
    app_name: str = "roamwise_ai"

    @property
    def has_valid_api_key(self) -> bool:
        key = (self.google_api_key or "").strip()
        return bool(key) and key.lower() not in PLACEHOLDER_KEYS

    @property
    def is_demo_mode(self) -> bool:
        return not self.has_valid_api_key

    @property
    def mode_label(self) -> str:
        return "Live Google ADK (Gemini)" if self.has_valid_api_key else "Demo Mode (Offline Sample Engine)"


def get_config(api_key_override: str | None = None) -> AppConfig:
    """Build AppConfig from environment variables with optional runtime override."""
    env_key = os.getenv("GOOGLE_API_KEY", "").strip()
    api_key = (api_key_override.strip() if api_key_override is not None else env_key)

    vertex_flag = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "FALSE").strip().lower() in {
        "true",
        "1",
        "yes",
    }
    model_name = os.getenv("ROAMWISE_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"

    raw_db = os.getenv("ROAMWISE_DB_PATH", "data/roamwise.db").strip() or "data/roamwise.db"
    db_path = Path(raw_db)
    if not db_path.is_absolute():
        db_path = PROJECT_ROOT / db_path

    exports_dir = PROJECT_ROOT / "exports"

    return AppConfig(
        google_api_key=api_key,
        use_vertex_ai=vertex_flag,
        model_name=model_name,
        db_path=db_path,
        exports_dir=exports_dir,
    )


def apply_runtime_credentials(config: AppConfig) -> None:
    """Export validated runtime credentials into os.environ for Google ADK."""
    if config.has_valid_api_key:
        os.environ["GOOGLE_API_KEY"] = config.google_api_key
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "TRUE" if config.use_vertex_ai else "FALSE"
