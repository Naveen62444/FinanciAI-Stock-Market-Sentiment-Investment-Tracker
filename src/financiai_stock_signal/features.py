from __future__ import annotations
import numpy as np
import pandas as pd


def technical_features(prices: pd.DataFrame) -> pd.DataFrame:
    df=prices.copy().sort_index()
    close=df["close"]
    df["return_1d"]=close.pct_change()
    df["return_5d"]=close.pct_change(5)
    df["return_20d"]=close.pct_change(20)
    df["volatility_10d"]=df["return_1d"].rolling(10).std()
    df["sma_5_gap"]=close/close.rolling(5).mean()-1
    df["sma_20_gap"]=close/close.rolling(20).mean()-1
    delta=close.diff();gain=delta.clip(lower=0).rolling(14).mean();loss=(-delta.clip(upper=0)).rolling(14).mean()
    rs=gain/loss.replace(0,np.nan);df["rsi_14"]=100-(100/(1+rs))
    df["volume_change_5d"]=df["volume"].pct_change(5)
    return df


def build_dataset(prices: pd.DataFrame, daily_sentiment: pd.DataFrame, horizon: int = 1, threshold: float = 0.0) -> pd.DataFrame:
    df=technical_features(prices)
    sentiment=daily_sentiment.copy()
    sentiment.index=pd.to_datetime(sentiment.index)
    df=df.join(sentiment,how="left")
    for col in ["sentiment_mean","sentiment_weighted","article_count","engagement_sum"]:
        if col not in df: df[col]=0.0
        df[col]=df[col].fillna(0.0)
    df["sentiment_3d"]=df["sentiment_weighted"].rolling(3).mean()
    df["sentiment_change"]=df["sentiment_weighted"].diff()
    df["future_return"]=df["close"].shift(-horizon)/df["close"]-1
    df["target_up"]=(df["future_return"]>threshold).astype(int)
    return df.replace([np.inf,-np.inf],np.nan).dropna()
