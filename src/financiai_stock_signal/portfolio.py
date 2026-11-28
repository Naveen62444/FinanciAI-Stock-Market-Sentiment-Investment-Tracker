"""Transparent holding-value calculations used by the FinanciAI dashboard.

All inputs are user-supplied. No tax treatment is inferred. Currency rates use
quote-currency units per one home-currency unit, e.g. 1 GBP = 1.27 USD.
"""
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class HoldingResult:
    shares: float
    gross_cost_home: float
    total_fees_home: float
    net_cash_invested_home: float
    current_market_value_home: float
    dividends_home: float
    net_value_home: float
    profit_loss_home: float
    return_pct: float
    status: str


def evaluate_holding(
    amount_invested_home: float,
    purchase_price_quote: float,
    current_price_quote: float,
    fx_at_purchase: float = 1.0,
    fx_now: float = 1.0,
    buy_fee_home: float = 0.0,
    other_fees_home: float = 0.0,
    dividends_home: float = 0.0,
) -> HoldingResult:
    """Evaluate an existing holding in the user's home currency.

    `amount_invested_home` is the amount used to buy shares, excluding fees.
    `fx_at_purchase` and `fx_now` are quote-currency units per 1 home-currency unit.
    Example for a GBP user holding a USD stock: 1 GBP = 1.27 USD -> 1.27.
    """
    values=(amount_invested_home,purchase_price_quote,current_price_quote,fx_at_purchase,fx_now,buy_fee_home,other_fees_home,dividends_home)
    if amount_invested_home <= 0 or purchase_price_quote <= 0 or current_price_quote < 0:
        raise ValueError("Investment and prices must be valid positive values")
    if fx_at_purchase <= 0 or fx_now <= 0:
        raise ValueError("FX rates must be greater than zero")
    if any(v < 0 for v in (buy_fee_home,other_fees_home,dividends_home)):
        raise ValueError("Fees and dividends cannot be negative")

    quote_amount=amount_invested_home*fx_at_purchase
    shares=quote_amount/purchase_price_quote
    current_market_value_home=(shares*current_price_quote)/fx_now
    total_fees=buy_fee_home+other_fees_home
    net_cash_invested=amount_invested_home+total_fees
    net_value=current_market_value_home+dividends_home
    pnl=net_value-net_cash_invested
    return_pct=(pnl/net_cash_invested)*100
    status="up" if pnl>0 else "down" if pnl<0 else "unchanged"
    return HoldingResult(shares,amount_invested_home,total_fees,net_cash_invested,current_market_value_home,
                         dividends_home,net_value,pnl,return_pct,status)
