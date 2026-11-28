"""Historical event-study utilities.

This module measures returns around a dated event. It does not prove that the
event caused the return. Use a benchmark and examine other news released in the
same window before drawing a conclusion.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import pandas as pd

@dataclass(frozen=True)
class EventStudyResult:
    event: str
    event_date: str
    effective_trading_date: str
    pre_return: float
    event_return: float
    post_return: float
    benchmark_event_return: float
    event_abnormal_return: float


def _next_session(index: pd.DatetimeIndex, date: pd.Timestamp) -> pd.Timestamp:
    candidates=index[index >= date]
    if len(candidates)==0:
        raise ValueError("Event date is after the available price history")
    return candidates[0]


def historical_event_study(
    prices: pd.DataFrame,
    benchmark: pd.DataFrame,
    event_name: str,
    event_date: str,
    pre_sessions: int = 1,
    post_sessions: int = 3,
) -> EventStudyResult:
    """Calculate raw and benchmark-adjusted returns around one event.

    `prices` and `benchmark` must have a DatetimeIndex and a `close` column.
    If the event falls on a weekend/holiday, the next available trading session
    is used. This simple version does not distinguish events announced before,
    during or after market hours; production research must store exact timestamps.
    """
    stock=prices[["close"]].rename(columns={"close":"stock"}).sort_index()
    market=benchmark[["close"]].rename(columns={"close":"market"}).sort_index()
    frame=stock.join(market,how="inner").dropna()
    frame.index=pd.to_datetime(frame.index).tz_localize(None)
    event_ts=_next_session(frame.index,pd.Timestamp(event_date))
    loc=frame.index.get_loc(event_ts)
    if loc < pre_sessions + 1 or loc + post_sessions >= len(frame):
        raise ValueError("Not enough sessions around the event window")
    stock_ret=frame.stock.pct_change()
    market_ret=frame.market.pct_change()
    event_stock=float(stock_ret.iloc[loc])
    event_market=float(market_ret.iloc[loc])
    pre=float(frame.stock.iloc[loc-1]/frame.stock.iloc[loc-pre_sessions-1]-1)
    post=float(frame.stock.iloc[loc+post_sessions]/frame.stock.iloc[loc]-1)
    return EventStudyResult(
        event=event_name,event_date=str(pd.Timestamp(event_date).date()),
        effective_trading_date=str(event_ts.date()),pre_return=pre,
        event_return=event_stock,post_return=post,
        benchmark_event_return=event_market,
        event_abnormal_return=event_stock-event_market,
    )


def results_frame(results: list[EventStudyResult]) -> pd.DataFrame:
    return pd.DataFrame([asdict(r) for r in results])
