from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
MASTER_PATH = BASE_DIR / "data" / "raw" / "01_fund_master.csv"
PERF_PATH = BASE_DIR / "data" / "processed" / "clean_performance.csv"

RISK_MAP = {
    "Low": ["Low", "Moderate"],
    "Moderate": ["Moderate", "High"],
    "High": ["High", "Very High"],
}

MASTER_COLS = ["amfi_code", "scheme_name", "fund_house", "category", "risk_category"]

COLUMNS = [
    "amfi_code",
    "scheme_name",
    "fund_house",
    "risk_category",
    "sharpe_ratio",
    "return_3yr_pct",
]


def load_data() -> pd.DataFrame:
    master = pd.read_csv(MASTER_PATH, dtype={"amfi_code": str})
    perf = pd.read_csv(PERF_PATH, dtype={"amfi_code": str})
    missing = [c for c in MASTER_COLS if c not in perf.columns]
    if not missing:
        return perf
    return perf.merge(master[["amfi_code"] + missing], on="amfi_code", how="left")


def recommend_funds(risk_appetite: str, top_n: int = 3, data: pd.DataFrame | None = None) -> pd.DataFrame:
    if risk_appetite not in RISK_MAP:
        raise ValueError(f"risk_appetite must be one of {list(RISK_MAP)}")
    funds = data if data is not None else load_data()
    filtered = funds[funds["risk_category"].isin(RISK_MAP[risk_appetite])]
    return filtered.nlargest(top_n, "sharpe_ratio")[COLUMNS].reset_index(drop=True)


def main() -> None:
    data = load_data()
    for appetite in RISK_MAP:
        print(f"\n=== {appetite} Risk — Top 3 Funds by Sharpe ===")
        print(recommend_funds(appetite, data=data).to_string(index=False))


if __name__ == "__main__":
    main()