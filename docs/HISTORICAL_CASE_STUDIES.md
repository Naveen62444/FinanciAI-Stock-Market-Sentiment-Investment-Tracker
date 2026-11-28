# Historical case studies

This project can use dated case studies to test whether the text pipeline captures an event's tone and whether a security moved unusually around the same time.

The event study must not claim causation from timing alone. Earnings, macroeconomic data, exchange rates, commodity prices and unrelated company announcements can occur in the same window.

## Suggested cases

### Sony and the move away from physical PlayStation discs

Sony Interactive Entertainment announced on 1 July 2026 that physical-disc production for new PlayStation releases would end from January 2028. A case study can retrieve Sony's Tokyo-listed price series, choose a broad Japanese benchmark and inspect the announcement session plus several later sessions.

Questions:

- Was the announcement sentiment mainly about margins, consumer choice or backlash?
- Did Sony move differently from the benchmark?
- Were there earnings or macro announcements in the same period?
- Did negative consumer sentiment persist beyond the first news cycle?

### US tariff announcement

A broad-market case study can compare the announcement timestamp with S&P 500, Nasdaq, sector ETFs, bonds, oil and safe-haven assets. This is better treated as a macro event than as a single-company forecast.

### Indian policy or political remarks

Use Nifty 50/Sensex plus affected sectors. For an austerity/import-conservation example, also include crude oil because oil may be a stronger explanatory variable than the speech alone.

### UK Budget

Use FTSE 100, FTSE 250, gilt yields and directly affected sectors. A budget may be neutral for the broad index while producing large moves in banks, homebuilders or gambling firms.

## Example event file

```csv
event_id,event_date,event_time_local,timezone,entity,event_type,title,source_url,notes
sony_discs_2026,2026-07-01,,Asia/Tokyo,Sony,company_strategy,Physical disc production ending in January 2028,OFFICIAL_URL,Use exact publication timestamp when available
us_tariffs_2025,2025-04-02,,America/New_York,US market,trade_policy,Reciprocal tariff announcement,REUTERS_URL,Macro event; inspect sectors and safe havens
india_austerity_2026,2026-05-10,,Asia/Kolkata,India market,political_statement,Fuel conservation and import restraint remarks,REUTERS_URL,Control for crude-price shock
uk_budget_2026,2026-10-28,,Europe/London,UK market,fiscal_policy,UK Budget,REUTERS_URL,Analyse sectors separately
```

Replace placeholders with the exact source URLs and timestamps before analysis.
