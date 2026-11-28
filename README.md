# FinanciAI Stock Signal

This project grows out of my MSc dissertation on stock-market trend analysis using sentiment from global news and economic events.

The dissertation showed me that sentiment can be useful, but it also showed me how easy it is to make a market model look better than it really is. News often reacts to price moves instead of causing them. Social posts can contain sarcasm, hype or coordinated promotion. A model can also leak future information if articles and prices are aligned carelessly.

So this version is not presented as a trading oracle. It is a research system that asks a narrower, testable question:

> Given information available at a particular point in time, does adding news and social sentiment improve the out-of-sample probability of the next trading session closing up or down?

The first version predicts **direction and probability**, not an exact future price. The output is an upward bias, downward bias or uncertain signal, together with validation metrics and the evidence collected for the company.

## What the program does

A user enters a company name:

```bash
financiai-stock-signal "Microsoft" --symbol MSFT
```

The pipeline then:

1. Resolves the company/ticker.
2. Downloads historical daily OHLCV data.
3. Collects recent company news.
4. Optionally collects recent news from a second provider.
5. Optionally collects public Reddit posts through the official OAuth API.
6. Scores each text item with a finance-specific sentiment model.
7. Aggregates sentiment by date.
8. Builds price, volatility, volume and sentiment features.
9. Creates a next-session direction label.
10. Evaluates a baseline Logistic Regression model with walk-forward validation.
11. Compares the model against majority-class and simple momentum baselines.
12. Saves fold metrics, predictions and the fitted research model.

## Why this is connected to my dissertation

My dissertation used Python, Pandas, NLTK and scikit-learn to combine financial-news sentiment and market information, reaching an 82% classification accuracy in that specific experiment.

I am treating that result as project history, not as proof that the new system will achieve 82% in live or out-of-sample conditions. This repository rebuilds the work around stronger time-series validation, clearer data lineage and more realistic baselines.

## Data sources

### Alpha Vantage

Used for symbol search, historical prices and its NEWS_SENTIMENT feed. An API key is required.

### NewsAPI (optional)

Used as a second news-discovery source. The `everything` endpoint can search recent articles by company name. An API key is required and plan restrictions apply.

### Reddit Data API (optional)

Used for public investing discussions through OAuth. The application uses a descriptive User-Agent and should respect rate limits, deletion requirements and the Reddit developer terms. The code does not scrape Reddit HTML.

### FinBERT

`ProsusAI/finbert` is used as the initial financial sentiment model. It returns positive, neutral and negative probabilities. Its model weights have non-commercial ShareAlike licensing, so the licence must be reviewed before any commercial deployment.

## Setup

Python 3.11 is recommended.

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -e .
```

Copy `.env.example` to `.env` and add only the keys for the sources you plan to use:

```text
ALPHA_VANTAGE_API_KEY=...
NEWSAPI_API_KEY=...
REDDIT_CLIENT_ID=...
REDDIT_CLIENT_SECRET=...
REDDIT_USER_AGENT=python:financiai-stock-signal:0.1.0 (by /u/your_username)
```

Never commit `.env` or API keys.

## Run

Alpha Vantage news and prices:

```bash
financiai-stock-signal "Microsoft" --symbol MSFT
```

Add NewsAPI:

```bash
financiai-stock-signal "Microsoft" --symbol MSFT --include-newsapi
```

Add authorised Reddit data:

```bash
financiai-stock-signal "Microsoft" --symbol MSFT --include-reddit
```

## Output

The CLI prints fold-by-fold walk-forward metrics and a research probability such as:

```text
Latest research probability of next-session UP: 57.4%
Signal: uncertain
```

The thresholds are deliberately conservative:

- `>= 60%`: upward bias
- `<= 40%`: downward bias
- between 40% and 60%: uncertain

These thresholds are starting assumptions. They must be tuned on validation data, not on the final test period.

## Model features

Price/volume features:

- 1-day, 5-day and 20-day returns
- 10-day realised volatility
- distance from 5-day and 20-day moving averages
- 14-day RSI
- 5-day volume change

Text-derived features:

- daily mean sentiment
- engagement-weighted sentiment
- article/post count
- engagement total
- 3-day sentiment mean
- sentiment change

## Validation approach

This project uses walk-forward `TimeSeriesSplit`, not a random train/test split. Every test fold occurs after its training fold.

The model is compared with:

- majority-class prediction
- previous-session momentum
- eventually, a price-only model and a price-plus-sentiment model

A sentiment model is only useful if it improves out-of-sample results consistently across companies and market regimes.

## Important limitations

- Sentiment is not the same as future return.
- News can follow price movement rather than lead it.
- Social-media data can be manipulated or unrepresentative.
- Company-name searches can return irrelevant articles.
- The starter implementation needs exchange-calendar and market-close alignment before serious evaluation.
- Corporate actions, survivorship bias, transaction costs and market regimes can change results.
- API availability, licensing and rate limits vary by provider.
- A high validation score on one company or period may not generalise.

This repository is for research and education. It is not investment advice, a price target or an automated trading recommendation.

## Project structure

```text
src/financiai_stock_signal/
├── cli.py
├── config.py
├── features.py
├── http.py
├── model.py
├── report.py
├── schemas.py
├── sentiment.py
└── providers/
    ├── alpha_vantage.py
    ├── newsapi.py
    └── reddit.py

docs/METHODOLOGY.md
tests/
.github/workflows/tests.yml
```

## Roadmap

- [x] Modular API clients
- [x] API-key and timeout handling
- [x] Local response caching
- [x] FinBERT sentiment scoring
- [x] Daily sentiment aggregation
- [x] Technical and sentiment features
- [x] Walk-forward Logistic Regression baseline
- [x] Majority and momentum baselines
- [x] Automated unit tests
- [ ] Exchange-calendar and market-close alignment
- [ ] Article deduplication and entity relevance filtering
- [ ] Price-only vs sentiment ablation study
- [ ] Probability calibration and Brier score
- [ ] LightGBM/XGBoost comparison
- [ ] Model explanations with SHAP
- [ ] Multi-company backtest
- [ ] Transaction-cost and turnover analysis
- [ ] FastAPI service
- [ ] Streamlit dashboard
- [ ] Scheduled data ingestion
- [ ] Model/data cards and experiment tracking

## Credits and licences

This project builds on:

- Alpha Vantage APIs for market/news data
- NewsAPI for article discovery
- Reddit Data API for authorised public discussion data
- ProsusAI FinBERT for financial sentiment
- scikit-learn for modelling and time-series validation

The repository code should use an MIT licence, but third-party data, APIs and model weights keep their own terms. In particular, Yahoo/yfinance data should only be used in line with Yahoo's terms, and ProsusAI FinBERT's model licence should be reviewed before commercial use.

## Author

Naveen Pilla  
Graduate Software Engineer & AI Engineer

- GitHub: Naveen62444
- LinkedIn: <https://www.linkedin.com/in/naveenpillauk/>
- Email: <pillanaveen62444@outlook.com>

## Historical event studies

Alongside the forecasting experiment, the repository includes a historical event-study module. This is useful for analysing cases such as a major company strategy announcement, a tariff announcement, a government Budget or a political speech.

```python
from financiai_stock_signal.event_study import historical_event_study

result = historical_event_study(
    prices=sony_prices,
    benchmark=nikkei_prices,
    event_name="Sony physical-disc strategy announcement",
    event_date="2026-07-01",
    pre_sessions=1,
    post_sessions=3,
)
print(result)
```

The result reports the stock return, benchmark return and a simple benchmark-adjusted return around the event. It does **not** prove that the event caused the price move. Exact timestamps, market hours, simultaneous news and sector/macro controls must be reviewed before making a conclusion.

See `docs/HISTORICAL_CASE_STUDIES.md` for suggested Sony, US tariff, India and UK Budget examples.

## Interactive market website

The repository now includes a Streamlit website:

```bash
streamlit run app.py
```

The website provides:

- a configurable watchlist of 50 large US-listed companies;
- current quote snapshots, session change, high, low and previous close;
- top 10 leaders and laggards within the watchlist;
- an interactive session-move chart;
- individual company quote/news exploration;
- a historical library of good, bad and mixed public narratives that coincided with market moves.

This is described as a watchlist rather than a definitive top-50-by-market-cap ranking. A production ranking needs a licensed market-cap/constituent dataset and scheduled refreshes. Quote freshness also depends on the Finnhub plan and exchange.

See `docs/DASHBOARD.md` for local and Streamlit deployment instructions.

## Simpler user experience

The dashboard has been simplified around four questions a normal user is likely to have:

1. **What is the market doing today?**
2. **Has my investment gone up or down?**
3. **What is happening with one company?**
4. **What are examples of news or public statements happening around large market moves?**

The **Check my investment** page accepts a company, purchase date, average purchase price and either the amount invested or number of shares. It calculates the estimated current holding value, gain/loss amount and return percentage from the latest available quote.

The date is stored for context, while the result deliberately uses the user's actual entered purchase price. This avoids pretending an end-of-day historical market quote is necessarily the price the user paid. The first version excludes brokerage charges, taxes, dividends, currency conversion, stock splits and partial disposals; these are listed clearly beside the result.

### Fees, dividends and currency conversion

The holding calculator now works in a chosen home currency and can include:

- buying commission;
- other user-entered platform/transaction/FX costs;
- net cash dividends already received;
- the FX rate at purchase;
- the FX rate now.

For a UK user holding a US share, the calculator interprets an FX entry such as `1 GBP = 1.27 USD` as `1.27`. It first converts the invested GBP amount into USD to estimate the shares represented by the inputs. The latest USD holding value is then converted back to GBP using today's user-entered rate.

The result is:

```text
cash put in = money used to buy shares + fees
current net value = current share value in home currency + net dividends received
profit/loss = current net value - cash put in
return % = profit/loss / cash put in × 100
```

The first version deliberately asks the user for actual FX rates and net dividends rather than silently guessing them. It does not calculate personal tax, reconstruct historic FX, account for stock splits, partial disposals, dividend reinvestment or multiple purchase lots.

## APIs and external services used

I have tried to keep the data layer explicit so it is clear which service is responsible for each part of the application.

| Service | Used for | Authentication | Link |
|---|---|---|---|
| **Finnhub** | Latest stock quote snapshots and recent company news in the Streamlit dashboard. Quote freshness depends on the exchange and Finnhub plan. | `FINNHUB_API_KEY` | [Finnhub API documentation](https://api.finnhub.io/docs/api) |
| **Frankfurter** | Current and historical **reference FX rates** used by the holding calculator. No API key is needed. Rates come from central banks and other official sources and are reference rates rather than broker execution prices. | None | [Frankfurter API](https://frankfurter.dev/) |
| **Alpha Vantage** | Historical equity prices, symbol search and the News & Sentiment feed used by the research pipeline. | `ALPHA_VANTAGE_API_KEY` | [Alpha Vantage API documentation](https://www.alphavantage.co/documentation/) |
| **NewsAPI** | Optional second source for searching recent company articles for sentiment research. | `NEWSAPI_API_KEY` | [NewsAPI documentation](https://newsapi.org/docs) |
| **Reddit API** | Optional authorised source for public posts used in social-sentiment experiments. The project does not scrape Reddit HTML. | Reddit credentials / OAuth | [Reddit API documentation](https://www.reddit.com/dev/api/) |
| **ProsusAI FinBERT** | Finance-specific positive, neutral and negative sentiment classification for news/social text. This is a model rather than a market-data API. | Model download | [FinBERT model card](https://huggingface.co/ProsusAI/finbert) |

### How those services fit together

```text
Finnhub
   ├── latest share-price snapshots
   └── recent company headlines

Frankfurter
   ├── historical reference FX rate for the purchase date
   └── latest reference FX rate for today's estimated holding value

Alpha Vantage
   ├── historical market data
   └── finance/news sentiment research data

NewsAPI + Reddit (optional)
   └── additional text sources
             ↓
          FinBERT
             ↓
      sentiment features
             ↓
  research / event-study pipeline
```

API keys belong in `.env` locally or deployment secrets. They should never be committed to GitHub.

### FX-rate note

The holding calculator now automatically requests a reference FX rate for the purchase date and the latest available reference rate when the home currency differs from the share currency. Frankfurter rates are useful for valuation research but may differ from the rate actually charged by a broker because brokers can apply spreads, intraday pricing and additional FX fees. If the user knows the actual broker conversion rate, the manual FX option remains available and is more accurate for that specific trade.
