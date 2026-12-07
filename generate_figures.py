"""Save every chart as a PNG (figures/) and every summary table as a CSV (data/summary/).

Run this to produce the images used in the report:

    python generate_figures.py
"""

import matplotlib

matplotlib.use("Agg")  # draw to files only; no window needed

import matplotlib.pyplot as plt

import analysis
import plots
from config import FIGURES_DIR, SUMMARY_DIR


def save_figure(fig, filename):
    fig.savefig(FIGURES_DIR / filename, dpi=200)
    plt.close(fig)
    print(f"  saved figures/{filename}")


def save_table(table, filename):
    table.to_csv(SUMMARY_DIR / filename)
    print(f"  saved data/summary/{filename}")


def main():
    FIGURES_DIR.mkdir(exist_ok=True)
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    df = analysis.load_data()
    print(f"Loaded {len(df)} postings\n")

    print("Job demand")
    save_figure(plots.job_counts_chart(analysis.job_counts(df)), "job_counts.png")

    print("Required skills")
    matrix = analysis.skill_matrix(df)
    save_figure(plots.skill_heatmap(matrix), "skills_heatmap.png")
    save_figure(plots.skill_group_chart(analysis.skill_matrix_by_group(df)), "skills_ai_vs_tech.png")
    save_table(matrix.round(1), "skill_percent_by_category.csv")

    print("Qualifications")
    degrees = analysis.degree_table(df)
    years = analysis.years_table(df)
    levels = analysis.experience_level_table(df)
    save_figure(plots.education_chart(degrees), "education_by_category.png")
    save_figure(plots.years_chart(years), "years_required.png")
    save_figure(plots.experience_level_chart(levels), "experience_level.png")
    save_table(degrees.round(1), "education_percent_by_category.csv")
    save_table(years, "years_required_by_category.csv")
    save_table(levels.round(1), "level_percent_by_category.csv")

    print("Salary and work model")
    salary = analysis.salary_table(df)
    work_models = analysis.work_model_table(df)
    save_figure(plots.salary_boxplot(df, salary), "salary_boxplot.png")
    save_figure(plots.work_model_chart(work_models), "work_model.png")
    save_table(salary, "salary_by_category.csv")
    save_table(work_models.round(1), "workmodel_by_category.csv")

    print("\nDone.")


if __name__ == "__main__":
    main()
