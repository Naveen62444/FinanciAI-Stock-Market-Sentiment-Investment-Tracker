"""Finnhub REST client for dashboard quotes and company news.

The dashboard uses REST snapshots rather than claiming exchange-grade streaming.
Finnhub may provide real-time or delayed data depending on exchange and plan.
"""
from __future__ import annotations
from datetime import date, timedelta, datetime, timezone
import requests
from ..schemas import TextItem

class FinnhubProvider:
    BASE="https://finnhub.io/api/v1"
    def __init__(self, api_key: str, timeout: int = 20):
        if not api_key:
            raise ValueError("FINNHUB_API_KEY is required")
        self.api_key=api_key;self.timeout=timeout;self.session=requests.Session()

    def _get(self,path: str,params: dict):
        response=self.session.get(f"{self.BASE}/{path}",params={**params,"token":self.api_key},timeout=self.timeout)
        if response.status_code==429: raise RuntimeError("Finnhub rate limit reached. Wait and refresh later.")
        response.raise_for_status();return response.json()

    def quote(self,symbol: str)->dict:
        q=self._get("quote",{"symbol":symbol})
        return {"symbol":symbol,"price":float(q.get("c") or 0),"change":float(q.get("d") or 0),
                "percent_change":float(q.get("dp") or 0),"high":float(q.get("h") or 0),
                "low":float(q.get("l") or 0),"open":float(q.get("o") or 0),
                "previous_close":float(q.get("pc") or 0),"timestamp":int(q.get("t") or 0)}

    def company_news(self,symbol: str,days: int=7)->list[TextItem]:
        end=date.today();start=end-timedelta(days=days)
        rows=self._get("company-news",{"symbol":symbol,"from":start.isoformat(),"to":end.isoformat()})
        items=[]
        for row in rows:
            ts=int(row.get("datetime") or 0)
            if not ts:continue
            items.append(TextItem(source=row.get("source","Finnhub"),title=row.get("headline","") or "",
                body=row.get("summary","") or "",published_at=datetime.fromtimestamp(ts,tz=timezone.utc),
                url=row.get("url","") or "",engagement=0.0))
        return items
