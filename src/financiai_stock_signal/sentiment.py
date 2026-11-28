from __future__ import annotations
import numpy as np
import pandas as pd
from .schemas import TextItem

LABEL_SCORE = {"positive": 1.0, "neutral": 0.0, "negative": -1.0}

class FinBertSentiment:
    """Lazy-load FinBERT so importing the rest of the app stays lightweight."""
    def __init__(self, model_name: str = "ProsusAI/finbert"):
        from transformers import pipeline
        self.classifier = pipeline("text-classification", model=model_name, top_k=None)

    def score(self, items: list[TextItem], batch_size: int = 16) -> pd.DataFrame:
        texts = [i.text()[:4000] for i in items]
        if not texts:
            return pd.DataFrame(columns=["published_at","source","title","url","sentiment","confidence","engagement"])
        raw = self.classifier(texts, batch_size=batch_size, truncation=True)
        rows=[]
        for item, scores in zip(items, raw):
            best=max(scores,key=lambda x:x["score"])
            normal={x["label"].lower():float(x["score"]) for x in scores}
            value=sum(LABEL_SCORE.get(label,0.0)*prob for label,prob in normal.items())
            rows.append({"published_at":item.published_at,"source":item.source,"title":item.title,
                         "url":item.url,"sentiment":value,"confidence":float(best["score"]),
                         "engagement":item.engagement})
        return pd.DataFrame(rows)


def aggregate_daily(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame(columns=["sentiment_mean","sentiment_weighted","article_count","engagement_sum"])
    df=frame.copy();df["date"]=pd.to_datetime(df["published_at"],utc=True).dt.tz_convert(None).dt.normalize()
    df["weight"]=1.0 + np.log1p(df["engagement"].clip(lower=0))
    df["weighted_value"]=df["sentiment"]*df["weight"]
    g=df.groupby("date")
    out=g.agg(sentiment_mean=("sentiment","mean"),article_count=("sentiment","size"),
              engagement_sum=("engagement","sum"),weighted_sum=("weighted_value","sum"),
              weight_sum=("weight","sum"))
    out["sentiment_weighted"]=out["weighted_sum"]/out["weight_sum"]
    return out.drop(columns=["weighted_sum","weight_sum"])
