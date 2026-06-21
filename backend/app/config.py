"""Application configuration, loaded from the repo-root .env file."""
from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# repo root = parent of backend/
BACKEND_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_DIR.parent
DATA_DIR = BACKEND_DIR / "data"
SEED_DIR = DATA_DIR / "seed"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(REPO_ROOT / ".env", BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    anthropic_api_key: str = ""
    openai_api_key: str = ""
    deepseek_api_key: str = ""
    gemini_api_key: str = ""
    qwen_api_key: str = ""

    openai_base_url: str = "https://api.openai.com/v1"
    anthropic_base_url: str = "https://api.anthropic.com/v1"
    deepseek_base_url: str = "https://api.deepseek.com"
    gemini_base_url: str = "https://generativelanguage.googleapis.com/v1beta"
    qwen_base_url: str = "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"

    database_url: str = "sqlite:///./data/astro_llm.db"
    cors_origins: str = "http://localhost:5173,http://localhost:4173,http://localhost:8000"
    enable_scheduler: bool = False
    probe_interval_minutes: int = 60
    max_concurrency: int = 6
    request_timeout: int = 90
    allow_live_runs: bool = True

    def key_for(self, provider: str) -> str:
        return {
            "anthropic": self.anthropic_api_key,
            "openai": self.openai_api_key,
            "deepseek": self.deepseek_api_key,
            "gemini": self.gemini_api_key,
            "qwen": self.qwen_api_key,
        }.get(provider, "")

    def base_url_for(self, provider: str) -> str:
        return {
            "anthropic": self.anthropic_base_url,
            "openai": self.openai_base_url,
            "deepseek": self.deepseek_base_url,
            "gemini": self.gemini_base_url,
            "qwen": self.qwen_base_url,
        }.get(provider, "")

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def sqlite_path(self) -> Path:
        # turn sqlite:///./data/x.db into an absolute path under backend/
        raw = self.database_url.replace("sqlite:///", "")
        p = Path(raw)
        if not p.is_absolute():
            p = BACKEND_DIR / p
        return p


settings = Settings()
