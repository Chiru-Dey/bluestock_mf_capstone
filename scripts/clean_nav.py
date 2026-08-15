from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = BASE_DIR / "data" / "raw" / "02_nav_history.csv"
OUT_PATH = BASE_DIR / "data" / "processed" / "clean_nav.csv"


def load_nav(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"])
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    return df


def dedupe(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop_duplicates(subset=["amfi_code", "date"], keep="first")


def filter_valid_nav(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["nav"] > 0]


def fill_holiday_gaps(df: pd.DataFrame) -> pd.DataFrame:
    frames = []
    for code, grp in df.groupby("amfi_code"):
        grp = grp.set_index("date")
        full_range = pd.date_range(grp.index.min(), grp.index.max(), freq="B")
        grp = grp.reindex(full_range).ffill()
        grp["amfi_code"] = code
        frames.append(grp.reset_index().rename(columns={"index": "date"}))
    return pd.concat(frames, ignore_index=True)[df.columns]


def validate(df: pd.DataFrame) -> None:
    assert df["nav"].notna().all() and df["nav"].gt(0).all(), "invalid NAV values"
    assert not df.duplicated(subset=["amfi_code", "date"]).any(), "duplicate keys"


def main() -> None:
    raw = load_nav(RAW_PATH)
    deduped = dedupe(raw)
    valid = filter_valid_nav(deduped)
    filled = fill_holiday_gaps(valid).sort_values(["amfi_code", "date"], ignore_index=True)
    validate(filled)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    filled.to_csv(OUT_PATH, index=False)

    print(
        f"rows_in={len(raw)} | duplicates={len(raw) - len(deduped)} | "
        f"invalid_nav={len(deduped) - len(valid)} | "
        f"holiday_rows_filled={len(filled) - len(valid)} | rows_out={len(filled)}"
    )


if __name__ == "__main__":
    main()