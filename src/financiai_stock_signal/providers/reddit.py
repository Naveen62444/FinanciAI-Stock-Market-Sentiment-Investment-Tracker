from __future__ import annotations
from datetime import datetime, timezone
import requests
from ..config import Settings
from ..schemas import TextItem

class RedditProvider:
    """Optional official OAuth-based Reddit source. Do not scrape Reddit HTML."""
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client_id = settings.require("reddit_client_id")
        self.client_secret = settings.require("reddit_client_secret")

    def _token(self) -> str:
        response = requests.post(
            "https://www.reddit.com/api/v1/access_token",
            auth=(self.client_id, self.client_secret), data={"grant_type":"client_credentials"},
            headers={"User-Agent":self.settings.reddit_user_agent}, timeout=30,
        )
        response.raise_for_status()
        return response.json()["access_token"]

    def search(self, query: str, limit: int = 100) -> list[TextItem]:
        token = self._token()
        response = requests.get(
            "https://oauth.reddit.com/search",
            params={"q":query, "sort":"new", "t":"week", "limit":min(limit,100), "type":"link"},
            headers={"Authorization":f"Bearer {token}", "User-Agent":self.settings.reddit_user_agent},
            timeout=30,
        )
        response.raise_for_status()
        items=[]
        for child in response.json().get("data",{}).get("children",[]):
            row=child.get("data",{})
            items.append(TextItem(
                source=f"reddit/{row.get('subreddit','unknown')}", title=row.get("title", ""),
                body=row.get("selftext", ""),
                published_at=datetime.fromtimestamp(row.get("created_utc",0), tz=timezone.utc),
                url="https://www.reddit.com" + row.get("permalink", ""),
                engagement=float(row.get("score",0)) + float(row.get("num_comments",0)),
            ))
        return items
