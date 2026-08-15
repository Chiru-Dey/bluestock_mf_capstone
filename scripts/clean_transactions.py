from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = BASE_DIR / "data" / "raw" / "08_investor_transactions.csv"
OUT_PATH = BASE_DIR / "data" / "processed" / "clean_transactions.csv"

VALID_TYPES = {"SIP", "Lumpsum", "Redemption"}
VALID_KYC = {"Verified", "Pending"}


def load_transactions(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def standardise_transaction_type(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().replace(
        {r"^sip.*": "SIP", r"^lump.*": "Lumpsum", r"^red.*": "Redemption"},
        regex=True,
    )


def standardise_kyc(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.title()


def parse_dates(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series, errors="coerce", dayfirst=True)
    mask = parsed.isna()
    if mask.any():
        parsed.loc[mask] = pd.to_datetime(series[mask], errors="coerce", format="mixed")
    return parsed


def clean_transactions(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    stats = {"rows_in": len(df)}

    df = df.assign(
        transaction_type=standardise_transaction_type(df["transaction_type"]),
        kyc_status=standardise_kyc(df["kyc_status"]),
        transaction_date=parse_dates(df["transaction_date"]),
        amount_inr=pd.to_numeric(df["amount_inr"], errors="coerce"),
    )

    stats["invalid_type"] = int((~df["transaction_type"].isin(VALID_TYPES)).sum())
    df = df[df["transaction_type"].isin(VALID_TYPES)]

    stats["invalid_amount"] = int((~(df["amount_inr"] > 0)).sum())
    df = df[df["amount_inr"] > 0]

    stats["invalid_kyc"] = int((~df["kyc_status"].isin(VALID_KYC)).sum())
    df = df[df["kyc_status"].isin(VALID_KYC)]

    stats["invalid_date"] = int(df["transaction_date"].isna().sum())
    df = df[df["transaction_date"].notna()]

    df = df.astype({"amount_inr": "int64"})
    stats["rows_out"] = len(df)
    return df.reset_index(drop=True), stats


def validate(df: pd.DataFrame) -> None:
    assert df["transaction_type"].isin(VALID_TYPES).all(), "invalid transaction_type"
    assert df["kyc_status"].isin(VALID_KYC).all(), "invalid kyc_status"
    assert (df["amount_inr"] > 0).all(), "non-positive amount"
    assert df["transaction_date"].notna().all(), "unparsed dates"


def main() -> None:
    raw = load_transactions(RAW_PATH)
    cleaned, stats = clean_transactions(raw)
    validate(cleaned)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(OUT_PATH, index=False)
    print(" | ".join(f"{k}={v}" for k, v in stats.items()))


if __name__ == "__main__":
    main()