from __future__ import annotations
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    alpha_vantage_api_key: str | None = os.getenv("ALPHA_VANTAGE_API_KEY")
    newsapi_api_key: str | None = os.getenv("NEWSAPI_API_KEY")
    reddit_client_id: str | None = os.getenv("REDDIT_CLIENT_ID")
    reddit_client_secret: str | None = os.getenv("REDDIT_CLIENT_SECRET")
    reddit_user_agent: str = os.getenv(
        "REDDIT_USER_AGENT", "python:financiai-stock-signal:0.1.0 (by /u/your_username)"
    )
    request_timeout_seconds: int = 30
    cache_dir: str = "data/raw"

    def require(self, field_name: str) -> str:
        value = getattr(self, field_name)
        if not value:
            env_name = field_name.upper()
            raise RuntimeError(f"Missing {env_name}. Add it to your environment or .env file.")
        return value
