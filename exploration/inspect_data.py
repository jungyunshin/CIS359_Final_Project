"""Exploration step 1: look at the raw dataset (size, columns, missing values, countries).

    python exploration/inspect_data.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
from config import RAW_DATASET_URL  # noqa: E402

df = pd.read_parquet(RAW_DATASET_URL)

print("shape:", df.shape)

print("\n=== Columns and types ===")
print(df.dtypes)

print("\n=== Missing values (%), top 30 ===")
print((df.isna().mean() * 100).round(1).sort_values(ascending=False).head(30))

# Look up the country column by name instead of assuming it.
country_columns = [c for c in df.columns if "country" in c.lower()]
print("\nCountry-related columns:", country_columns)
for column in country_columns:
    print(df[column].value_counts().head(10))

title_columns = [c for c in df.columns if "title" in c.lower()]
print("\nJob-title columns:", title_columns)

print("\n=== First 3 rows ===")
print(df.head(3).T)
