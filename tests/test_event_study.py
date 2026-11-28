import pandas as pd
from financiai_stock_signal.event_study import historical_event_study

def test_event_study_uses_next_available_session():
    idx=pd.bdate_range("2025-01-01",periods=15)
    stock=pd.DataFrame({"close":[100+i for i in range(15)]},index=idx)
    market=pd.DataFrame({"close":[200+i*.5 for i in range(15)]},index=idx)
    event=idx[6].strftime("%Y-%m-%d")
    result=historical_event_study(stock,market,"example",event)
    assert result.effective_trading_date==event
    assert isinstance(result.event_abnormal_return,float)
