"""Exploration step 2: see which job titles are common among U.S. postings.

This is how the job categories in config.py were chosen.

    python exploration/explore_titles.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
from clean_data import filter_us  # noqa: E402
from config import RAW_DATASET_URL  # noqa: E402

df = pd.read_parquet(RAW_DATASET_URL)
us = filter_us(df)
print("U.S. postings:", len(us))

# Cast a wide net with AI / data keywords, then read the most common titles.
title_text = us["title"].fillna("") + " | " + us["normalized_title"].fillna("")
broad_pattern = (r"data|machine learning|\bml\b|\bai\b|artificial intelligence|analytics"
                 r"|scientist|business intelligence|\bbi\b")
matches = us[title_text.str.contains(broad_pattern, case=False, regex=True)]
print("Postings matching the broad keywords:", len(matches))

print("\n=== 60 most common normalized titles ===")
print(matches["normalized_title"].str.lower().value_counts().head(60).to_string())
