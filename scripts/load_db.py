import sqlite3
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROC_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"

RENAMES = {
    "quarter": "date",
    "period": "date",
    "as_of_date": "date",
    "holding_date": "date",
    "stock": "stock_symbol",
    "symbol": "stock_symbol",
    "close": "close_value",
    "index": "index_name",
    "net_inflows_crore": "net_inflow_crore",
}

RAW_SOURCES = {
    "dim_fund": "01_fund_master.csv",
    "fact_portfolio": "09_portfolio_holdings.csv",
    "fact_aum": "03_aum_by_fund_house.csv",
    "fact_sip_industry": "04_monthly_sip_inflows.csv",
    "fact_category_inflows": "05_category_inflows.csv",
    "fact_folio_count": "06_industry_folio_count.csv",
    "fact_benchmark_index": "10_benchmark_indices.csv",
}

TABLE_COLS = {
    "dim_fund": ["amfi_code", "fund_house", "scheme_name", "category", "sub_category", "plan",
                 "launch_date", "benchmark", "expense_ratio_pct", "exit_load_pct",
                 "fund_manager", "risk_category", "sebi_category_code"],
    "fact_portfolio": ["amfi_code", "stock_symbol", "stock_name", "sector", "weight_pct",
                       "market_value_cr", "current_price_inr", "portfolio_date"],
    "fact_aum": ["fund_house", "date", "aum_crore", "num_schemes"],
    "fact_sip_industry": ["month", "sip_inflow_crore", "active_sip_accounts_crore",
                          "new_sip_accounts_lakh", "sip_aum_lakh_crore", "yoy_growth_pct"],
    "fact_category_inflows": ["month", "category", "net_inflow_crore"],
    "fact_folio_count": ["month", "total_folios_crore", "equity_folios_crore", "debt_folios_crore",
                         "hybrid_folios_crore", "others_folios_crore"],
    "fact_benchmark_index": ["index_name", "date", "close_value"],
}

PERF_COLS = ["amfi_code", "as_of_date", "return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
             "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio", "sortino_ratio",
             "std_dev_ann_pct", "max_drawdown_pct", "morningstar_rating", "expense_ratio_pct",
             "flag_negative_sharpe", "flag_expense_ratio"]

CLEAN_NAMES = {
    "dim_fund": "clean_fund_master.csv",
    "fact_portfolio": "clean_portfolio_holdings.csv",
    "fact_aum": "clean_aum_by_fund_house.csv",
    "fact_sip_industry": "clean_monthly_sip_inflows.csv",
    "fact_category_inflows": "clean_category_inflows.csv",
    "fact_folio_count": "clean_industry_folio_count.csv",
    "fact_benchmark_index": "clean_benchmark_indices.csv",
}

LOAD_ORDER = ["dim_fund", "dim_date", "fact_nav", "fact_transactions", "fact_performance",
              "fact_portfolio", "fact_aum", "fact_sip_industry", "fact_category_inflows",
              "fact_folio_count", "fact_benchmark_index"]


def read_raw(table: str) -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / RAW_SOURCES[table])
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns=RENAMES)
    missing = [c for c in TABLE_COLS[table] if c not in df.columns]
    if missing:
        raise KeyError(f"{table}: missing {missing} | actual columns: {list(df.columns)}")
    return df[TABLE_COLS[table]]


def iso(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series).dt.strftime("%Y-%m-%d")


def build_dim_date(start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    dates = pd.date_range(start, end, freq="D")
    return pd.DataFrame({
        "date_id": dates.strftime("%Y%m%d").astype(int),
        "date": dates.strftime("%Y-%m-%d"),
        "year": dates.year,
        "month": dates.month,
        "quarter": dates.quarter,
        "is_weekday": (dates.dayofweek < 5).astype(int),
    })


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    DB_PATH.unlink(missing_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.executescript(SCHEMA_PATH.read_text())

    engine = create_engine(f"sqlite:///{DB_PATH}")
    frames = {}

    for table in RAW_SOURCES:
        df = read_raw(table)
        if table == "fact_benchmark_index":
            df = df.assign(date=iso(df["date"]))
        df.to_csv(PROC_DIR / CLEAN_NAMES[table], index=False)
        frames[table] = df

    nav = pd.read_csv(PROC_DIR / "clean_nav.csv", parse_dates=["date"])
    as_of = nav["date"].max()
    frames["fact_nav"] = nav.assign(nav_date=iso(nav["date"]))[["amfi_code", "nav_date", "nav"]]

    frames["fact_transactions"] = pd.read_csv(PROC_DIR / "clean_transactions.csv")

    perf = pd.read_csv(PROC_DIR / "clean_performance.csv")
    flags = [c for c in ("flag_negative_sharpe", "flag_expense_ratio") if c in perf.columns]
    perf[flags] = perf[flags].astype(int)
    perf["as_of_date"] = as_of.strftime("%Y-%m-%d")
    frames["fact_performance"] = perf[[c for c in PERF_COLS if c in perf.columns]]

    all_dates = pd.concat([nav["date"], pd.to_datetime(frames["fact_benchmark_index"]["date"])])
    frames["dim_date"] = build_dim_date(all_dates.min(), all_dates.max())

    for table in LOAD_ORDER:
        frames[table].to_sql(table, engine, if_exists="append", index=False)

    with sqlite3.connect(DB_PATH) as con:
        assert not con.execute("PRAGMA foreign_key_check").fetchall(), "FK violations"
        for table in LOAD_ORDER:
            print(f"{table}: {con.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]} rows")


if __name__ == "__main__":
    main()