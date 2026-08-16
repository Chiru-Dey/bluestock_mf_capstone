# Scripts

Run the full pipeline from the repo root: `python run_pipeline.py` (add `--live` to fetch mfapi.in NAV first).

| Script | Purpose |
| --- | --- |
| data_injestion.py | Load and profile the 10 raw CSV datasets |
| live_nav_fetch.py | Fetch live NAV JSON from mfapi.in for 5 bluechip schemes |
| clean_nav.py | Parse dates, sort, forward-fill holidays, dedupe, validate NAV > 0 |
| clean_transactions.py | Standardise transaction types, validate amounts and KYC values |
| clean_performance.py | Validate returns, flag negative Sharpe, check expense-ratio bounds |
| load_db.py | Load cleaned CSVs into the SQLite star schema |
| recommender.py | Top-3 fund recommender by risk appetite (Low / Moderate / High) |