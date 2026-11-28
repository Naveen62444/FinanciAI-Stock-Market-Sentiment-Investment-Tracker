from __future__ import annotations
from dataclasses import dataclass
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FEATURES=["return_1d","return_5d","return_20d","volatility_10d","sma_5_gap","sma_20_gap","rsi_14",
          "volume_change_5d","sentiment_mean","sentiment_weighted","article_count","engagement_sum",
          "sentiment_3d","sentiment_change"]

@dataclass
class FoldResult:
    fold:int; accuracy:float; balanced_accuracy:float; f1:float; precision:float; recall:float; roc_auc:float


def make_pipeline() -> Pipeline:
    numeric=Pipeline([("imputer",SimpleImputer(strategy="median")),("scale",StandardScaler())])
    return Pipeline([("prep",ColumnTransformer([("numeric",numeric,FEATURES)])),
                     ("model",LogisticRegression(max_iter=2000,class_weight="balanced",C=0.5))])


def walk_forward_evaluate(df: pd.DataFrame, splits: int = 5, gap: int = 1):
    X=df[FEATURES];y=df["target_up"]
    cv=TimeSeriesSplit(n_splits=splits,gap=gap)
    rows=[];predictions=[]
    for fold,(train_idx,test_idx) in enumerate(cv.split(X),1):
        pipe=make_pipeline();pipe.fit(X.iloc[train_idx],y.iloc[train_idx])
        pred=pipe.predict(X.iloc[test_idx]);prob=pipe.predict_proba(X.iloc[test_idx])[:,1]
        truth=y.iloc[test_idx]
        auc=roc_auc_score(truth,prob) if truth.nunique()==2 else float("nan")
        rows.append(FoldResult(fold,accuracy_score(truth,pred),balanced_accuracy_score(truth,pred),
                               f1_score(truth,pred,zero_division=0),precision_score(truth,pred,zero_division=0),
                               recall_score(truth,pred,zero_division=0),auc))
        predictions.append(pd.DataFrame({"date":X.iloc[test_idx].index,"actual":truth.values,"predicted":pred,"probability_up":prob}))
    return pd.DataFrame([r.__dict__ for r in rows]),pd.concat(predictions,ignore_index=True)


def fit_final(df: pd.DataFrame, path: str):
    pipe=make_pipeline();pipe.fit(df[FEATURES],df["target_up"])
    Path(path).parent.mkdir(parents=True,exist_ok=True);joblib.dump(pipe,path);return pipe


def compare_with_baselines(df: pd.DataFrame, predictions: pd.DataFrame) -> dict:
    merged=predictions.set_index("date").join(df[["return_1d"]],how="left")
    majority=int(df["target_up"].mean()>=0.5)
    return {"model_accuracy":float((merged.actual==merged.predicted).mean()),
            "majority_accuracy":float((merged.actual==majority).mean()),
            "momentum_accuracy":float((merged.actual==(merged.return_1d>0).astype(int)).mean())}
