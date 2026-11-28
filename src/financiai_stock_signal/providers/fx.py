"""Reference FX rates from Frankfurter.

Frankfurter aggregates central-bank/official-source reference rates. They are
not broker execution quotes; rates update when the upstream official sources
publish new observations.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date
import requests

@dataclass(frozen=True)
class FxRate:
    base: str
    quote: str
    rate: float
    rate_date: str

class FrankfurterFxProvider:
    BASE="https://api.frankfurter.dev/v2/rates"
    def __init__(self,timeout: int=20): self.timeout=timeout

    def latest(self,base: str,quote: str)->FxRate:
        base=base.upper();quote=quote.upper()
        if base==quote:return FxRate(base,quote,1.0,str(date.today()))
        r=requests.get(self.BASE,params={"base":base,"quotes":quote},timeout=self.timeout);r.raise_for_status()
        rows=r.json()
        if not rows:raise RuntimeError(f"No FX reference rate returned for {base}/{quote}")
        row=rows[0];return FxRate(row["base"],row["quote"],float(row["rate"]),row["date"])

    def historical(self,base: str,quote: str,on_date: date)->FxRate:
        base=base.upper();quote=quote.upper()
        if base==quote:return FxRate(base,quote,1.0,str(on_date))
        r=requests.get(self.BASE,params={"base":base,"quotes":quote,"date":on_date.isoformat()},timeout=self.timeout);r.raise_for_status()
        rows=r.json()
        if not rows:raise RuntimeError(f"No historical FX reference rate returned for {base}/{quote} on {on_date}")
        row=rows[0];return FxRate(row["base"],row["quote"],float(row["rate"]),row["date"])
