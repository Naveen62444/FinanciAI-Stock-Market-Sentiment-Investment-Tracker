# Methodology

## Target

The first implementation predicts **next-session direction**, not an exact share price:

`target_up = 1` when the next close-to-close return is above 0%; otherwise `0`.

This is deliberate. Exact-price forecasts can look precise while hiding large uncertainty. A directional probability is easier to evaluate and calibrate.

## Timing rule

Each feature must be available before the prediction timestamp. Articles published after market close should be assigned to the next trading session. The starter code aggregates by calendar date; production work must add exchange calendars and explicit cut-offs before final evaluation.

## Validation

Use walk-forward `TimeSeriesSplit` with a gap. Never randomly shuffle time-series samples. Compare against:

1. Majority class.
2. Previous-day momentum.
3. Price-only logistic regression.
4. Price + news sentiment.
5. Price + news + Reddit sentiment.

Sentiment only adds value if the out-of-sample result beats those baselines consistently after costs and across several companies/regimes.

## Metrics

- Balanced accuracy
- ROC AUC
- F1, precision and recall
- Brier score / calibration (next milestone)
- Turnover and simple transaction-cost-adjusted return (research only)

## Leakage checks

- Fit all preprocessing inside each training fold.
- Deduplicate syndicated articles before aggregation.
- Do not use revised fundamentals or future engagement counts.
- Do not choose the company, period or threshold after seeing test results.
