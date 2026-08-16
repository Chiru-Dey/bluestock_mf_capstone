# Data

| Folder | Contents |
| --- | --- |
| `raw/` | 10 packaged CSV datasets + 5 live NAV CSVs from mfapi.in |
| `processed/` | Cleaned CSVs and analytics outputs (scorecard, VaR, cohorts, HHI) |
| `db/` | `bluestock_mf.db` (SQLite; gitignored — rebuild with `python run_pipeline.py`) |

## Raw Datasets

| File | Rows | Description |
| --- | --- | --- |
| 01_fund_master.csv | 40 | Scheme master: AMC, category, expense ratio, risk grade, fund manager |
| 02_nav_history.csv | ~46,000 | Daily NAV, 40 schemes, Jan 2022 – May 2026 |
| 03_aum_by_fund_house.csv | ~90 | Quarterly AUM (Rs. crore), top 10 fund houses |
| 04_monthly_sip_inflows.csv | 48 | Industry SIP inflow, active accounts, registrations |
| 05_category_inflows.csv | ~144 | Monthly net inflows by category, FY 2024-25 |
| 06_industry_folio_count.csv | 21 | Folio milestones by asset class |
| 07_scheme_performance.csv | 40 | Returns, Sharpe, Sortino, alpha, beta, drawdown |
| 08_investor_transactions.csv | ~32,000 | SIP / Lumpsum / Redemption with demographics |
| 09_portfolio_holdings.csv | ~320 | Top equity holdings with sector weights |
| 10_benchmark_indices.csv | ~8,000 | Nifty 50/100, Midcap 150, BSE SmallCap, CRISIL indices |

## Authenticity

NAV anchored to mfapi.in (HDFC Top 100 = Rs. 892.45, Oct 2024, code 125497); industry figures from AMFI monthly/quarterly notes. Transactions are synthetic with real geographic and demographic distributions. Educational use only.