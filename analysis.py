"""Analysis functions: no plotting and no printing, only tables.

`main.py`, `generate_figures.py` and `build_html.py` all call these functions, so
every script reports exactly the same numbers.
"""

import json
import re

import pandas as pd

from config import (
    CATEGORY_ORDER, CLEAN_DATA_PATH, DEGREE_COLUMNS, DEGREE_RULES, EXPERIENCE_LEVEL_ORDER,
    GRADUATE_DEGREES, MAX_PLAUSIBLE_YEARS, NO_DEGREE_LABEL, SKILLS, WORK_MODELS, YEARS_PATTERN,
)

_YEARS_REGEX = re.compile(YEARS_PATTERN, re.IGNORECASE)


# ------------------------------------------------------------------- loading
def parse_skills(raw):
    """Turn the JSON list stored in `skills_required` into "a | b | c" (None if missing)."""
    if pd.isna(raw):
        return None
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return " | ".join(str(skill).strip() for skill in parsed)
    except json.JSONDecodeError:
        pass
    return str(raw)


def lowest_degree(text):
    """Return the lowest degree mentioned in `text`, or the "Not mentioned" label."""
    for name, pattern in DEGREE_RULES:
        if re.search(pattern, text, flags=re.IGNORECASE):
            return name
    return NO_DEGREE_LABEL


def first_years(text):
    """Return the first plausible "N years" number in `text`, or None."""
    match = _YEARS_REGEX.search(text)
    if match and int(match.group(1)) <= MAX_PLAUSIBLE_YEARS:
        return int(match.group(1))
    return None


def load_data(path=CLEAN_DATA_PATH):
    """Read the cleaned CSV and add the columns the analyses need."""
    df = pd.read_csv(path)
    df["skills_text"] = df["skills_required"].apply(parse_skills)

    qualification_text = (
        df["minimum_qualifications"].fillna("") + " " + df["education_level"].fillna("")
    )
    df["has_qualification_text"] = (
        df["minimum_qualifications"].notna() | df["education_level"].notna()
    )
    df["min_degree"] = qualification_text.apply(lowest_degree)
    df["years_required"] = df["minimum_qualifications"].fillna("").apply(first_years)
    return df


# ------------------------------------------------------------------ job demand
def job_counts(df):
    """Number of postings per job category."""
    return df["job_category"].value_counts().reindex(CATEGORY_ORDER).fillna(0).astype(int)


def group_counts(df):
    """Number of postings per group ("AI / Data" vs "Other Tech")."""
    return df["job_group"].value_counts()


# ---------------------------------------------------------------------- skills
def skill_percentages(postings):
    """Percent of `postings` that list each skill in SKILLS."""
    text = postings["skills_text"].fillna("")
    return pd.Series({
        skill: text.str.contains(pattern, case=case_sensitive, regex=True).mean() * 100
        for skill, (pattern, case_sensitive) in SKILLS.items()
    })


def top_skills(df, category, n=12):
    """Top `n` skills for one category. Returns (percentages, number of postings used)."""
    postings = df[(df["job_category"] == category) & df["skills_text"].notna()]
    # kind="stable": skills with equal percentages keep their SKILLS order, so results never change between runs
    ranked = skill_percentages(postings).sort_values(ascending=False, kind="stable")
    return ranked.head(n), len(postings)


def _skill_matrix(df, by):
    """Percent of postings listing each skill, grouped by the column `by` (skills x groups)."""
    postings = df[df["skills_text"].notna()]
    overall = {}
    rows = {}
    for skill, (pattern, case_sensitive) in SKILLS.items():
        has_skill = postings["skills_text"].str.contains(pattern, case=case_sensitive, regex=True)
        rows[skill] = has_skill.groupby(postings[by]).mean() * 100
        overall[skill] = has_skill.mean() * 100
    matrix = pd.DataFrame(rows).T
    return matrix, pd.Series(overall)


def skill_matrix(df):
    """Skills (rows, most common first) x job categories (columns), in percent."""
    matrix, overall = _skill_matrix(df, "job_category")
    matrix = matrix[CATEGORY_ORDER]
    return matrix.loc[overall.sort_values(ascending=False, kind="stable").index]


def skill_matrix_by_group(df):
    """Skills (rows) x job groups (columns), in percent."""
    matrix, _ = _skill_matrix(df, "job_group")
    return matrix


# -------------------------------------------------------------- qualifications
def degree_table(df):
    """Percent of postings per minimum degree, for each job category."""
    postings = df[df["has_qualification_text"]]
    table = pd.crosstab(postings["job_category"], postings["min_degree"], normalize="index") * 100
    return table.reindex(index=CATEGORY_ORDER, columns=DEGREE_COLUMNS).fillna(0)


def graduate_share(df):
    """Percent of postings that require a Master's/PhD, among postings that name a degree."""
    postings = df[df["has_qualification_text"] & (df["min_degree"] != NO_DEGREE_LABEL)]
    share = postings.groupby("job_category")["min_degree"].apply(
        lambda degrees: degrees.isin(GRADUATE_DEGREES).mean() * 100
    )
    return share.reindex(CATEGORY_ORDER)


def years_table(df):
    """Count, median and mean of the years of experience asked for, per category."""
    postings = df.dropna(subset=["years_required"])
    stats = postings.groupby("job_category")["years_required"].agg(["count", "median", "mean"])
    return stats.reindex(CATEGORY_ORDER).round(1)


def experience_level_table(df):
    """Percent of postings per experience level (Entry / Mid / Senior ...), per category."""
    postings = df.dropna(subset=["experience_level"])
    table = pd.crosstab(postings["job_category"], postings["experience_level"], normalize="index") * 100
    known = [level for level in EXPERIENCE_LEVEL_ORDER if level in table.columns]
    others = [level for level in table.columns if level not in known]
    return table.reindex(index=CATEGORY_ORDER)[known + others].fillna(0)


# ---------------------------------------------------------------------- salary
def salary_table(df):
    """Posting count and salary percentiles (USD per year) per category."""
    postings = df.dropna(subset=["salary_annual"])
    stats = postings.groupby("job_category")["salary_annual"].agg(
        n="count",
        p25=lambda s: s.quantile(0.25),
        median="median",
        p75=lambda s: s.quantile(0.75),
        mean="mean",
    )
    return stats.reindex(CATEGORY_ORDER).round(0)


def salary_by_group(df):
    """Posting count and median salary per job group."""
    postings = df.dropna(subset=["salary_annual"])
    return postings.groupby("job_group")["salary_annual"].agg(["count", "median"]).round(0)


def salary_by_level(df):
    """Median salary and posting count per category and experience level (Entry/Mid/Senior)."""
    postings = df.dropna(subset=["salary_annual"])
    postings = postings[postings["experience_level"].isin(["Entry", "Mid", "Senior"])]
    kwargs = dict(index="job_category", columns="experience_level", values="salary_annual")
    medians = postings.pivot_table(aggfunc="median", **kwargs).reindex(CATEGORY_ORDER)
    counts = postings.pivot_table(aggfunc="count", **kwargs).reindex(CATEGORY_ORDER)
    return medians, counts


def salary_by_work_model(df):
    """Posting count and median salary per work model."""
    postings = df.dropna(subset=["salary_annual", "work_model"])
    return postings.groupby("work_model")["salary_annual"].agg(["count", "median"]).round(0)


# ------------------------------------------------------------------ work model
def work_model_table(df):
    """Percent of postings that are Remote / Hybrid / On-site, per category."""
    postings = df.dropna(subset=["work_model"])
    columns = [model for model in WORK_MODELS if model in postings["work_model"].unique()]
    table = pd.crosstab(postings["job_category"], postings["work_model"], normalize="index") * 100
    return table.reindex(index=CATEGORY_ORDER)[columns].fillna(0)


def work_model_by_group(df):
    """Percent of postings that are Remote / Hybrid / On-site, per job group."""
    postings = df.dropna(subset=["work_model"])
    columns = [model for model in WORK_MODELS if model in postings["work_model"].unique()]
    table = pd.crosstab(postings["job_group"], postings["work_model"], normalize="index") * 100
    return table[columns]
