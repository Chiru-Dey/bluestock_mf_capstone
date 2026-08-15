from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = BASE_DIR / "data" / "raw" / "07_scheme_performance.csv"
MASTER_PATH = BASE_DIR / "data" / "raw" / "01_fund_master.csv"
OUT_PATH = BASE_DIR / "data" / "processed" / "clean_performance.csv"

RETURN_COLS = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct"]
METRIC_COLS = RETURN_COLS + [
    "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct",
]
EXPENSE_RANGE = (0.1, 2.5)


def load_performance() -> pd.DataFrame:
    return pd.read_csv(RAW_PATH)


def coerce_numeric(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    coerced = df[METRIC_COLS].apply(pd.to_numeric, errors="coerce")
    non_numeric = int((df[METRIC_COLS].notna() & coerced.isna()).sum().sum())
    df[METRIC_COLS] = coerced
    return df, non_numeric


def attach_expense_ratio(df: pd.DataFrame) -> pd.DataFrame:
    if "expense_ratio_pct" in df.columns:
        return df
    master = pd.read_csv(MASTER_PATH, usecols=["amfi_code", "expense_ratio_pct"])
    return df.merge(master, on="amfi_code", how="left")


def clean_performance(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    stats = {"rows_in": len(df)}

    df, stats["non_numeric"] = coerce_numeric(df)

    stats["invalid_returns"] = int(df[RETURN_COLS].isna().any(axis=1).sum())
    df = df.dropna(subset=RETURN_COLS)

    df["flag_negative_sharpe"] = np.where(df["sharpe_ratio"] < 0, True, False)
    stats["negative_sharpe"] = int(df["flag_negative_sharpe"].sum())

    df = attach_expense_ratio(df)
    df["expense_ratio_pct"] = pd.to_numeric(df["expense_ratio_pct"], errors="coerce")
    df["flag_expense_ratio"] = ~df["expense_ratio_pct"].between(*EXPENSE_RANGE)
    stats["expense_out_of_range"] = int(df["flag_expense_ratio"].sum())

    stats["rows_out"] = len(df)
    return df.reset_index(drop=True), stats


def validate(df: pd.DataFrame) -> None:
    assert df[RETURN_COLS].notna().all().all(), "non-numeric return values"
    assert df["flag_negative_sharpe"].dtype == bool, "sharpe flag type"
    assert df["flag_expense_ratio"].dtype == bool, "expense flag type"


def main() -> None:
    cleaned, stats = clean_performance(load_performance())
    validate(cleaned)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(OUT_PATH, index=False)
    print(" | ".join(f"{k}={v}" for k, v in stats.items()))


if __name__ == "__main__":
    main()