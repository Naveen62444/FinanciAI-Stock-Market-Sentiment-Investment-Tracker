# Dashboard

Run locally:

```bash
pip install -e .
pip install -r requirements.txt
streamlit run app.py
```

The Top 50 page is a configurable 50-company large-cap watchlist. It is not presented as a definitive live market-cap ranking because rankings change and require a licensed constituent/market-cap source.

Quote snapshots are cached for 60 seconds. The provider's exchange coverage, delay and plan determine whether a quote is real-time or delayed. A true streaming version should use Finnhub WebSocket or another licensed streaming feed, but free-plan rate limits and connection limits must be respected.

For deployment on Streamlit Community Cloud, connect the GitHub repository and add `FINNHUB_API_KEY` in app secrets. Never store the key in GitHub.

## Currency data

The investment calculator uses Frankfurter for automatic current and historical reference FX rates. Frankfurter does not require an API key and publishes reference rates sourced from central banks and other official providers. It is not an execution-price feed, so the application keeps a manual override for the user's actual broker FX rate.
