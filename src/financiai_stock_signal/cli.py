from __future__ import annotations
import argparse,json
from pathlib import Path
import pandas as pd
from .config import Settings
from .providers.alpha_vantage import AlphaVantageProvider
from .providers.newsapi import NewsApiProvider
from .providers.reddit import RedditProvider
from .sentiment import FinBertSentiment,aggregate_daily
from .features import build_dataset
from .model import walk_forward_evaluate,fit_final,compare_with_baselines,FEATURES

def main():
    p=argparse.ArgumentParser(description="FinanciAI stock-direction research pipeline")
    p.add_argument("company",help="Company name, e.g. Microsoft")
    p.add_argument("--symbol",help="Ticker override, e.g. MSFT")
    p.add_argument("--days",type=int,default=14)
    p.add_argument("--include-newsapi",action="store_true")
    p.add_argument("--include-reddit",action="store_true")
    args=p.parse_args();settings=Settings();av=AlphaVantageProvider(settings)
    symbol=args.symbol
    if not symbol:
        matches=av.search_symbol(args.company)
        if not matches: raise SystemExit("No ticker match found")
        symbol=matches[0]["1. symbol"]
        print(f"Resolved {args.company!r} to {symbol}. Use --symbol to override.")
    prices=av.daily_prices(symbol)
    items=av.news(symbol)
    if args.include_newsapi: items += NewsApiProvider(settings).search(args.company,args.days)
    if args.include_reddit: items += RedditProvider(settings).search(f'"{args.company}" OR ${symbol}')
    print(f"Collected {len(items)} text items")
    scored=FinBertSentiment().score(items);daily=aggregate_daily(scored)
    dataset=build_dataset(prices,daily)
    metrics,preds=walk_forward_evaluate(dataset)
    print("\nWalk-forward folds\n",metrics.to_string(index=False))
    print("\nMean metrics\n",metrics.mean(numeric_only=True).to_string())
    print("\nBaselines\n",json.dumps(compare_with_baselines(dataset,preds),indent=2))
    Path("reports").mkdir(exist_ok=True);metrics.to_csv(f"reports/{symbol}_fold_metrics.csv",index=False);preds.to_csv(f"reports/{symbol}_predictions.csv",index=False)
    model=fit_final(dataset,f"models/{symbol}_logistic.joblib")
    probability=float(model.predict_proba(dataset[FEATURES].iloc[[-1]])[:,1][0])
    print(f"\nLatest research probability of next-session UP: {probability:.1%}")
    print("Research only. Not a price target or investment advice.")
if __name__=="__main__":main()
