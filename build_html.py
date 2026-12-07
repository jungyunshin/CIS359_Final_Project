"""Build the static web dashboard (docs/index.html) that GitHub Pages can serve.

    python build_html.py

The analysis tables are computed here in Python and embedded as JSON into
templates/dashboard.html. The page itself only needs a browser (Chart.js is loaded
from a CDN), so visitors do not have to install anything.
"""

import json

import analysis
from config import CATEGORY_ORDER, DEGREE_COLUMNS, DOCS_DIR, TEMPLATE_PATH, WORK_MODELS

TOP_SKILLS_IN_DASHBOARD = 15


def as_floats(values):
    return [float(v) for v in values]


def build_dashboard_data(df):
    """Collect every table the dashboard shows into one JSON-serialisable dict."""
    skills = {}
    for category in CATEGORY_ORDER:
        percentages, n_postings = analysis.top_skills(df, category, n=TOP_SKILLS_IN_DASHBOARD)
        percentages = percentages.round(1)
        skills[category] = {
            "n": int(n_postings),
            "labels": list(percentages.index),
            "values": as_floats(percentages.values),
        }

    degrees = analysis.degree_table(df).round(1)
    years = analysis.years_table(df).fillna(0)
    salary = analysis.salary_table(df).fillna(0)
    work_models = analysis.work_model_table(df).reindex(columns=WORK_MODELS).fillna(0).round(1)

    return {
        "order": CATEGORY_ORDER,
        "total": int(len(df)),
        "counts": [int(v) for v in analysis.job_counts(df).values],
        "groups": {name: int(count) for name, count in analysis.group_counts(df).items()},
        "skills": skills,
        "degree": {
            "cols": DEGREE_COLUMNS,
            "rows": {c: as_floats(degrees.loc[c]) for c in CATEGORY_ORDER},
        },
        "grad": as_floats(analysis.graduate_share(df).fillna(0).round(1).values),
        "years": {
            "median": as_floats(years["median"]),
            "n": [int(v) for v in years["count"]],
        },
        "salary": {
            c: {
                "n": int(salary.loc[c, "n"]),
                "p25": float(salary.loc[c, "p25"]),
                "median": float(salary.loc[c, "median"]),
                "p75": float(salary.loc[c, "p75"]),
            }
            for c in CATEGORY_ORDER
        },
        "workmodel": {
            "cols": WORK_MODELS,
            "rows": {c: as_floats(work_models.loc[c]) for c in CATEGORY_ORDER},
        },
    }


def main():
    df = analysis.load_data()
    data = build_dashboard_data(df)

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    page = template.replace("__DATA__", json.dumps(data))

    DOCS_DIR.mkdir(exist_ok=True)
    output = DOCS_DIR / "index.html"
    output.write_text(page, encoding="utf-8")
    print("Created", output)


if __name__ == "__main__":
    main()
