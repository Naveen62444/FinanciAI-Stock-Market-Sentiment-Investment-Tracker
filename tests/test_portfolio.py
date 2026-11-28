import pytest
from financiai_stock_signal.portfolio import evaluate_holding

def test_profit_with_fees_dividends_same_currency():
    r=evaluate_holding(1000,100,125,buy_fee_home=10,other_fees_home=5,dividends_home=20)
    assert r.shares==10
    assert r.current_market_value_home==1250
    assert r.net_cash_invested_home==1015
    assert r.net_value_home==1270
    assert r.profit_loss_home==255
    assert r.return_pct==pytest.approx(255/1015*100)

def test_currency_conversion_gbp_to_usd():
    # £1000 converted at $1.25/£ -> $1250. $100 stock => 12.5 shares.
    # At $110 and $1.10/£ those shares are worth £1250.
    r=evaluate_holding(1000,100,110,fx_at_purchase=1.25,fx_now=1.10)
    assert r.shares==pytest.approx(12.5)
    assert r.current_market_value_home==pytest.approx(1250)
    assert r.profit_loss_home==pytest.approx(250)

def test_rejects_invalid_fx():
    with pytest.raises(ValueError): evaluate_holding(1000,100,110,fx_now=0)
