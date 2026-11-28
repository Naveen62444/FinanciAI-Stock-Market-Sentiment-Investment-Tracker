from __future__ import annotations
from datetime import datetime
from ..config import Settings
from ..http import CachedHttpClient
from ..schemas import TextItem

class NewsApiProvider:
    BASE_URL = "https://newsapi.org/v2/everything"
    def __init__(self, settings: Settings):
        self.settings = settings
        self.api_key = settings.require("newsapi_api_key")
        self.http = CachedHttpClient(settings.cache_dir, settings.request_timeout_seconds)

    def search(self, company_name: str, days: int = 7, page_size: int = 100) -> list[TextItem]:
        from datetime import datetime, timezone, timedelta
        start = (datetime.now(timezone.utc) - timedelta(days=days)).date().isoformat()
        data = self.http.get_json(self.BASE_URL, {
            "q": f'"{company_name}"', "from": start, "language": "en",
            "sortBy": "publishedAt", "pageSize": min(page_size, 100), "apiKey": self.api_key
        })
        return [TextItem(
            source=(a.get("source") or {}).get("name", "newsapi"),
            title=a.get("title") or "", body=a.get("description") or "",
            published_at=datetime.fromisoformat(a["publishedAt"].replace("Z", "+00:00")),
            url=a.get("url") or "", engagement=0.0,
        ) for a in data.get("articles", []) if a.get("publishedAt")]
