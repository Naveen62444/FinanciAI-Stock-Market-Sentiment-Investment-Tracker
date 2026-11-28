from __future__ import annotations
from datetime import datetime, timezone
import pandas as pd
from ..config import Settings
from ..http import CachedHttpClient
from ..schemas import TextItem

BASE_URL = "https://www.alphavantage.co/query"

class AlphaVantageProvider:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.api_key = settings.require("alpha_vantage_api_key")
        self.http = CachedHttpClient(settings.cache_dir, settings.request_timeout_seconds)

    def search_symbol(self, company_name: str) -> list[dict]:
        data = self.http.get_json(BASE_URL, {
            "function": "SYMBOL_SEARCH", "keywords": company_name, "apikey": self.api_key
        })
        return data.get("bestMatches", [])

    def daily_prices(self, symbol: str, outputsize: str = "full") -> pd.DataFrame:
        data = self.http.get_json(BASE_URL, {
            "function": "TIME_SERIES_DAILY", "symbol": symbol,
            "outputsize": outputsize, "apikey": self.api_key
        })
        if "Error Message" in data or "Note" in data or "Information" in data:
            raise RuntimeError(data.get("Error Message") or data.get("Note") or data.get("Information"))
        series = data.get("Time Series (Daily)", {})
        if not series:
            raise RuntimeError("Alpha Vantage returned no daily price data")
        frame = pd.DataFrame.from_dict(series, orient="index").rename(columns={
            "1. open":"open", "2. high":"high", "3. low":"low", "4. close":"close", "5. volume":"volume"
        })
        frame.index = pd.to_datetime(frame.index)
        frame = frame.astype(float).sort_index()
        frame.index.name = "date"
        return frame

    def news(self, symbol: str, limit: int = 200) -> list[TextItem]:
        data = self.http.get_json(BASE_URL, {
            "function": "NEWS_SENTIMENT", "tickers": symbol,
            "sort": "LATEST", "limit": limit, "apikey": self.api_key
        })
        items = []
        for row in data.get("feed", []):
            raw = row.get("time_published", "")
            try:
                dt = datetime.strptime(raw[:15], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc)
            except ValueError:
                continue
            items.append(TextItem(
                source=row.get("source", "alpha_vantage"),
                title=row.get("title", ""), body=row.get("summary", ""),
                published_at=dt, url=row.get("url", ""), engagement=0.0,
            ))
        return items
