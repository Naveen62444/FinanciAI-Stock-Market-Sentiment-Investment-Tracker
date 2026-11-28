from __future__ import annotations
import pandas as pd

def signal_label(probability_up: float) -> str:
    if probability_up >= 0.60: return "upward bias"
    if probability_up <= 0.40: return "downward bias"
    return "uncertain"

def latest_report(symbol: str, company: str, dataset: pd.DataFrame, model) -> dict:
    row=dataset.iloc[[-1]]
    probability=float(model.predict_proba(row[model.feature_names_in_] if hasattr(model,'feature_names_in_') else row)[:,1][0])
    return {"symbol":symbol,"company":company,"as_of":str(dataset.index[-1].date()),
            "probability_up":round(probability,4),"signal":signal_label(probability),
            "important_note":"Research signal only. This is not a price target or investment advice."}
