# live_nav_fetch.py
import time
import requests
import pandas as pd
from pathlib import Path

SCHEMES = {
    "sbi_bluechip":     119551,
    "icici_bluechip":   120503,
    "nippon_large_cap": 118632,
    "axis_bluechip":    119092,
    "kotak_bluechip":   120841,
}

BASE_URL = "https://api.mfapi.in/mf"
RAW_DIR  = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)


def fetch_scheme_df(code: int) -> pd.DataFrame:
    url = f"{BASE_URL}/{code}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    payload = response.json()
    df = pd.DataFrame(payload["data"])

    # Correct types (dates are DD-MM-YYYY, nav arrives as a string)
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    df["nav"]  = pd.to_numeric(df["nav"], errors="coerce")

    return df


def main() -> None:
    results = []
    for slug, code in SCHEMES.items():
        output_path = RAW_DIR / f"nav_{slug}_{code}.csv"
        try:
            df = fetch_scheme_df(code)
            df.to_csv(output_path, index=False)
            print(f"OK   {slug} ({code}): {df.shape[0]} rows -> {output_path}")
            results.append((slug, code, df.shape[0], "saved"))
        except Exception as exc:
            print(f"FAIL {slug} ({code}): {exc}")
            results.append((slug, code, 0, f"error: {exc}"))
        time.sleep(0.5)  
        
if __name__ == "__main__":
    main()