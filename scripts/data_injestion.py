import pandas as pd
import os

data_dir = "data/raw/"

csv_files = sorted([f for f in os.listdir(data_dir) if f.endswith(".csv")])

for file in csv_files:
    filepath = os.path.join(data_dir, file)
    df = pd.read_csv(filepath)

    print(f"FILE: {file}")
    print("=" * 60)

    print("\n--- shape ---")
    print(df.shape)

    print("\n--- .dtypes ---")
    print(df.dtypes)

    print("\n--- .head() ---")
    print(df.head())

    print("\n")

