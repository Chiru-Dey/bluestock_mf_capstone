# Data Dictionary — Bluestock MF Analytics Platform

Database: `data/db/bluestock_mf.db` (SQLite)
Conventions: dates ISO-8601 `TEXT`; units embedded in column names (`_crore`, `_lakh`, `_pct`, `_inr`); boolean flags stored as `0/1`; PK = primary key, FK = foreign key.

| Table | Rows (approx.) | Primary Key | Source Dataset | Cleaning Script |
|---|---|---|---|---|
| dim_fund | 40 | amfi_code | 01_fund_master.csv | scripts/load_db.py |
| dim_date | ~1,600 | date_id | generated | scripts/load_db.py |
| fact_nav | 46,000 | (amfi_code, nav_date) | 02_nav_history.csv | scripts/clean_nav.py |
| fact_transactions | 32,000 | tx_id | 08_investor_transactions.csv | scripts/clean_transactions.py |
| fact_performance | 40 | amfi_code | 07_scheme_performance.csv | scripts/clean_performance.py |
| fact_portfolio | 320 | (amfi_code, stock_symbol) | 09_portfolio_holdings.csv | scripts/load_db.py |
| fact_aum | ~90 | (fund_house, date) | 03_aum_by_fund_house.csv | scripts/load_db.py |
| fact_sip_industry | 48 | month | 04_monthly_sip_inflows.csv | scripts/load_db.py |
| fact_category_inflows | ~144 | (month, category) | 05_category_inflows.csv | scripts/load_db.py |
| fact_folio_count | 21 | month | 06_industry_folio_count.csv | scripts/load_db.py |
| fact_benchmark_index | ~8,000 | (index_name, date) | 10_benchmark_indices.csv | scripts/load_db.py |

## dim_fund
Scheme master dimension (AMFI public data).

| Column | Type | Key | Description |
|---|---|---|---|
| amfi_code | TEXT | PK | AMFI unique scheme code (e.g. 125497 = HDFC Top 100 Direct) |
| fund_house | TEXT | | AMC name (e.g. SBI Mutual Fund) |
| scheme_name | TEXT | | Official scheme name |
| category | TEXT | | Equity / Debt / Hybrid |
| sub_category | TEXT | | Large Cap / Mid Cap / Small Cap / Liquid / etc. |
| plan | TEXT | | Regular or Direct |
| launch_date | TEXT | | Launch date (YYYY-MM-DD) |
| benchmark | TEXT | | Official benchmark index |
| expense_ratio_pct | REAL | | Annual expense ratio % (0.1–2.5) |
| exit_load_pct | REAL | | Exit load % |
| fund_manager | TEXT | | Primary fund manager |
| risk_category | TEXT | | SEBI riskometer: Low / Moderate / High / Very High |
| sebi_category_code | TEXT | | EC01 = LargeCap, EC03 = SmallCap, DC01 = Liquid |

## dim_date
Generated calendar dimension covering NAV + benchmark date range.

| Column | Type | Key | Description |
|---|---|---|---|
| date_id | INTEGER | PK | Surrogate key, YYYYMMDD |
| date | TEXT | UQ | ISO date |
| year | INTEGER | | Calendar year |
| month | INTEGER | | Calendar month (1–12) |
| quarter | INTEGER | | Calendar quarter (1–4) |
| is_weekday | INTEGER | | 1 = Mon–Fri, 0 = weekend |

## fact_nav
Daily NAV fact; holidays forward-filled, duplicates removed, NAV > 0 enforced.

| Column | Type | Key | Description |
|---|---|---|---|
| amfi_code | TEXT | PK, FK dim_fund | Scheme code |
| nav_date | TEXT | PK, FK dim_date | NAV date (business days) |
| nav | REAL | | NAV in Rs. (CHECK > 0) |
| daily_return_pct | REAL | | nav_t / nav_t-1 − 1 in %; populated Day 4, NULL at load |

## fact_transactions
Investor transactions (simulated, real distributions); type/amount/KYC/date validated.

| Column | Type | Key | Description |
|---|---|---|---|
| tx_id | INTEGER | PK | Row identifier |
| investor_id | TEXT | | Investor key (INV000001–INV005000) |
| amfi_code | TEXT | FK dim_fund | Scheme transacted |
| transaction_date | TEXT | | Transaction date |
| transaction_type | TEXT | | SIP / Lumpsum / Redemption (standardised) |
| amount_inr | INTEGER | | Amount in Rs. (CHECK > 0) |
| state | TEXT | | Investor state (12 states) |
| city | TEXT | | Investor city |
| city_tier | TEXT | | T30 / B30 per AMFI classification |
| age_group | TEXT | | 18-25 / 26-35 / 36-45 / 46-55 / 56+ |
| gender | TEXT | | Male / Female |
| annual_income_lakh | REAL | | Annual income Rs. lakh |
| payment_mode | TEXT | | UPI / Net Banking / Mandate / Cheque |
| kyc_status | TEXT | | Verified / Pending |

## fact_performance
Per-scheme risk/return metrics; returns numeric-validated, Sharpe and expense-ratio flags.

| Column | Type | Key | Description |
|---|---|---|---|
| amfi_code | TEXT | PK, FK dim_fund | Scheme code |
| as_of_date | TEXT | | Metrics as-of date (latest NAV date) |
| return_1yr_pct | REAL | | 1-year absolute return % |
| return_3yr_pct | REAL | | 3-year CAGR % |
| return_5yr_pct | REAL | | 5-year CAGR % |
| benchmark_3yr_pct | REAL | | Benchmark 3-year CAGR % |
| alpha | REAL | | return_3yr − benchmark_3yr |
| beta | REAL | | Market sensitivity (1.0 = market) |
| sharpe_ratio | REAL | | Risk-adjusted return (>1 good) |
| sortino_ratio | REAL | | Downside-only risk-adjusted return |
| std_dev_ann_pct | REAL | | Annualised std dev of daily returns % |
| max_drawdown_pct | REAL | | Worst peak-to-trough decline (negative) |
| morningstar_rating | INTEGER | | 1–5 stars |
| expense_ratio_pct | REAL | | Joined from fund master for range check |
| flag_negative_sharpe | INTEGER | | 1 if sharpe_ratio < 0 |
| flag_expense_ratio | INTEGER | | 1 if expense ratio outside 0.1–2.5% |

## fact_portfolio
Top equity holdings per scheme as of 2025-12-31.

| Column | Type | Key | Description |
|---|---|---|---|
| amfi_code | TEXT | PK, FK dim_fund | Scheme code |
| stock_symbol | TEXT | PK | Exchange ticker (e.g. HDFCBANK) |
| stock_name | TEXT | | Company name |
| sector | TEXT | | Sector classification |
| weight_pct | REAL | | Portfolio weight % (CHECK > 0) |
| market_value_cr | REAL | | Market value Rs. crore (nullable) |
| current_price_inr | REAL | | Latest price Rs. (nullable) |
| portfolio_date | TEXT | | Holdings as-of date (2025-12-31) |

## fact_aum
Quarterly AUM by fund house (AMFI quarterly reports).

| Column | Type | Key | Description |
|---|---|---|---|
| fund_house | TEXT | PK | AMC name |
| date | TEXT | PK | Quarter label |
| aum_crore | REAL | | AUM in Rs. crore (CHECK > 0) |
| num_schemes | INTEGER | | Active schemes count |

## fact_sip_industry
Industry-wide monthly SIP statistics (AMFI Monthly Note).

| Column | Type | Key | Description |
|---|---|---|---|
| month | TEXT | PK | YYYY-MM |
| sip_inflow_crore | REAL | | Monthly SIP inflow Rs. crore |
| active_sip_accounts_crore | REAL | | Active SIP accounts in crore |
| new_sip_accounts_lakh | REAL | | New registrations in lakh |
| sip_aum_lakh_crore | REAL | | SIP AUM in Rs. lakh crore |
| yoy_growth_pct | REAL | | YoY inflow growth % |

## fact_category_inflows
Monthly net inflows by fund category, FY 2024-25.

| Column | Type | Key | Description |
|---|---|---|---|
| month | TEXT | PK | YYYY-MM |
| category | TEXT | PK | Large Cap / Mid Cap / Small Cap / ELSS / Liquid / etc. |
| net_inflow_crore | REAL | | Net inflow Rs. crore (can be negative) |

## fact_folio_count
Industry folio milestones by asset class (AMFI published).

| Column | Type | Key | Description |
|---|---|---|---|
| month | TEXT | PK | Milestone month |
| total_folios_crore | REAL | | Total folios in crore (13.26 → 26.12) |
| equity_folios_crore | REAL | | Equity folios in crore |
| debt_folios_crore | REAL | | Debt folios in crore |
| hybrid_folios_crore | REAL | | Hybrid folios in crore |
| others_folios_crore | REAL | | Other folios in crore |

## fact_benchmark_index
Daily closing values for benchmark indices (NSE/BSE).

| Column | Type | Key | Description |
|---|---|---|---|
| index_name | TEXT | PK | NIFTY50 / Nifty 100 / Nifty Midcap 150 / BSE SmallCap / CRISIL Liquid / Gilt |
| date | TEXT | PK | ISO date |
| close_value | REAL | | Index close |