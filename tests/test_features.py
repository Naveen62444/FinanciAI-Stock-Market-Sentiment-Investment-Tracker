import pandas as pd
from financiai_stock_signal.features import build_dataset

def test_dataset_has_binary_target():
    idx=pd.date_range("2024-01-01",periods=80,freq="D")
    prices=pd.DataFrame({"open":range(80),"high":range(1,81),"low":range(80),"close":[100+i*.1 for i in range(80)],"volume":[1000+i for i in range(80)]},index=idx)
    sentiment=pd.DataFrame({"sentiment_mean":0.1,"sentiment_weighted":0.1,"article_count":2,"engagement_sum":3},index=idx)
    data=build_dataset(prices,sentiment)
    assert set(data.target_up.unique()).issubset({0,1})
    assert "future_return" in data
