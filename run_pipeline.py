"""Master runner: extract -> clean -> load (SQLite)."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

ETL_STAGES = [
    "scripts/data_injestion.py",
    "scripts/clean_nav.py",
    "scripts/clean_transactions.py",
    "scripts/clean_performance.py",
    "scripts/load_db.py",
]
LIVE_FETCH = "scripts/live_nav_fetch.py"


def run(script):
    print(f"\n=== {script} ===")
    return subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT).returncode


def main():
    stages = ([LIVE_FETCH] if "--live" in sys.argv else []) + ETL_STAGES
    for script in stages:
        if run(script):
            sys.exit(f"Pipeline failed at {script}")
    print("\nPipeline complete: data/db/bluestock_mf.db refreshed")


if __name__ == "__main__":
    main()