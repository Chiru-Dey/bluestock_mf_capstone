# Bluestock Mutual Fund Analytics Platform

End-to-end data engineering capstone for Bluestock Fintech: an automated ETL pipeline over public Indian
mutual-fund data (AMFI India, mfapi.in, NSE/BSE), a SQLite star schema, risk-adjusted fund analytics
(Sharpe, Sortino, Alpha, Beta, VaR), investor-behaviour analysis and a 5-page interactive Power BI dashboard.

| 40 real schemes | 10 datasets | 87K+ rows | 4.5 yrs NAV history | 8-table star schema | 5 dashboard pages |

## Project Overview

Solves five business problems: fragmented AMFI data (P1), no risk-adjusted fund comparison (P2), no
benchmark tracking (P3), investor-behaviour blind spot (P4) and slow static reporting (P5). Delivers the
eight project objectives (O1–O8): automated ETL, normalised SQL schema, EDA, performance metrics,
BI dashboard, demographic analytics, benchmark/alpha report and full documentation.

## Tech Stack

Python 3.12 (managed with **uv**), Pandas, NumPy, SciPy, Matplotlib / Seaborn / Plotly, SQLAlchemy +
SQLite, Requests (mfapi.in), Jupyter, Power BI Desktop.

## Repository Structure
bluestock_mf_capstone/
├── data/
│   ├── raw/            # 10 packaged CSVs + 5 live NAV CSVs from mfapi.in
│   ├── processed/      # cleaned CSVs + analytics outputs (scorecard, VaR, cohorts, HHI)
│   └── db/             # bluestock_mf.db (gitignored; rebuilt by the pipeline)
├── notebooks/          # ingestion, EDA, performance, advanced analytics notebooks
├── scripts/            # ETL, cleaning, DB loader, recommender
├── sql/                # schema.sql (8-table star schema) + analytical queries
├── dashboard/          # Power BI workbook, PDF export, page screenshots, theme, logo
├── reports/            # final report (LaTeX + ReportLab), presentation generator, charts, data dictionary
├── run_pipeline.py     # master runner: extract -> clean -> load
├── pyproject.toml      # uv project definition
├── uv.lock             # locked dependency set
├── requirements.txt    # pip-equivalent dependency list
└── .python-version     # pinned interpreter


## Setup (uv)

```bash
git clone https://github.com/Chiru-Dey/bluestock_mf_capstone.git
cd bluestock_mf_capstone

uv venv
uv sync


uv run python run_pipeline.py
