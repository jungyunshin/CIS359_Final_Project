"""Step 1 of the pipeline: build data/us_tech_jobs.csv from the raw Hugging Face dataset.

    python clean_data.py                      # downloads the dataset (needs internet)
    python clean_data.py --source local.parquet

Steps: keep U.S. postings -> classify job titles -> drop duplicates -> convert pay
to USD per year -> save.
"""

import argparse

import pandas as pd

from config import (
    CLEAN_DATA_PATH, HOURS_PER_YEAR, JOB_CATEGORY_RULES, NOISE_PATTERN, RAW_DATASET_URL,
    SALARY_UNIT_TO_ANNUAL, SALARY_VALID_RANGE, UNIT_GUESS_THRESHOLD, US_COUNTRY_NAMES,
    US_LOCATION_PATTERN,
)

DUPLICATE_KEY = ["title", "company_name", "location_resolved"]


def filter_us(df):
    """Keep postings located in the U.S.

    The `country` column writes the U.S. in several ways, and some rows have no
    country at all, so those are matched on their location text instead.
    """
    country = df["country"].str.strip().str.lower()
    is_us = country.isin(US_COUNTRY_NAMES)

    location_text = df["location_resolved"].fillna("") + " " + df["locations"].fillna("")
    us_by_location = df["country"].isna() & location_text.str.contains(US_LOCATION_PATTERN, regex=True)
    return df[is_us | us_by_location].copy()


def assign_categories(df):
    """Add `job_category` and `job_group` from title keywords.

    Rules are tried in order and the first match wins (see JOB_CATEGORY_RULES).
    Rows that match no rule, or that match NOISE_PATTERN, keep an empty category.
    """
    df = df.copy()
    title_text = df["title"].fillna("") + " | " + df["normalized_title"].fillna("")
    is_noise = title_text.str.contains(NOISE_PATTERN, case=False, regex=True)

    df["job_category"] = pd.Series(index=df.index, dtype="object")
    df["job_group"] = pd.Series(index=df.index, dtype="object")
    for category, group, pattern in JOB_CATEGORY_RULES:
        matches = title_text.str.contains(pattern, case=False, regex=True)
        unassigned = matches & df["job_category"].isna() & ~is_noise
        df.loc[unassigned, "job_category"] = category
        df.loc[unassigned, "job_group"] = group
    return df


def add_annual_salary(df):
    """Add `salary_annual`: the midpoint of the posted range, converted to USD per year."""
    df = df.copy()
    midpoint = df[["salary_min", "salary_max"]].mean(axis=1)

    unit = df["salary_rate_unit"].str.strip().str.lower()
    multiplier = unit.map(SALARY_UNIT_TO_ANNUAL)
    # Missing unit: assume yearly for large amounts, hourly for small ones.
    guess = pd.Series(1.0, index=df.index).where(midpoint >= UNIT_GUESS_THRESHOLD, HOURS_PER_YEAR)
    multiplier = multiplier.fillna(guess)

    df["salary_annual"] = midpoint * multiplier
    low, high = SALARY_VALID_RANGE
    out_of_range = (df["salary_annual"] < low) | (df["salary_annual"] > high)
    df.loc[out_of_range, "salary_annual"] = pd.NA
    return df


def print_summary(df):
    print("\n=== Postings per group ===")
    print(df["job_group"].value_counts())
    print("\n=== Postings per job category ===")
    print(df["job_category"].value_counts())
    print("Total:", len(df))

    print("\n=== Sample titles per category (check for misclassified postings) ===")
    for category in df["job_category"].unique():
        titles = df.loc[df["job_category"] == category, "title"]
        print(f"\n[{category}]")
        print(titles.sample(min(8, len(titles)), random_state=2).tolist())

    print("\n=== Missing values (%) ===")
    columns = ["skills_required", "minimum_qualifications", "experience_level",
               "education_level", "salary_annual", "work_model"]
    print((df[columns].isna().mean() * 100).round(1))

    print("\n=== Salary postings and median per category ===")
    print(df.groupby("job_category")["salary_annual"].agg(["count", "median"]).round(0))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", default=RAW_DATASET_URL,
                        help="path or URL of the raw parquet file (default: Hugging Face)")
    args = parser.parse_args()

    raw = pd.read_parquet(args.source)
    print("Raw postings:", len(raw))

    us = filter_us(raw)
    print("U.S. postings:", len(us))

    tech = assign_categories(us)
    tech = tech[tech["job_category"].notna()].copy()

    before = len(tech)
    tech = tech.drop_duplicates(subset=DUPLICATE_KEY)
    print(f"Duplicates removed: {before} -> {len(tech)} ({before - len(tech)} dropped)")

    tech = add_annual_salary(tech)
    print_summary(tech)

    CLEAN_DATA_PATH.parent.mkdir(exist_ok=True)
    tech.to_csv(CLEAN_DATA_PATH, index=False, encoding="utf-8-sig")
    print(f"\nSaved {CLEAN_DATA_PATH}")


if __name__ == "__main__":
    main()
