"""Interactive explorer for the U.S. AI & tech job-market analysis.

Run:  python main.py
Pick an analysis from the menu; a table is printed and a chart window opens.
Close the chart window to return to the menu.
"""

import matplotlib.pyplot as plt

import analysis
import plots
from config import CATEGORY_ORDER

MENU = """
==============================================
 What Skills Do Employers Want?
 U.S. AI & Tech Job Market Explorer
==============================================
 1. Job demand          (postings per job category)
 2. Required skills     (top skills for one job)
 3. Qualifications      (degree and experience)
 4. Salary              (annual salary by job)
 5. Work model          (Remote / Hybrid / On-site)
 0. Exit
"""


def choose_category(df):
    """Ask the user to pick one job category and return its name."""
    print("\nChoose a job category:")
    for number, category in enumerate(CATEGORY_ORDER, start=1):
        count = (df["job_category"] == category).sum()
        print(f"  {number}. {category} ({count} postings)")
    while True:
        answer = input("Enter a number: ").strip()
        if answer.isdigit() and 1 <= int(answer) <= len(CATEGORY_ORDER):
            return CATEGORY_ORDER[int(answer) - 1]
        print("Please enter a valid number.")


def show_job_demand(df):
    counts = analysis.job_counts(df)
    print("\n=== Postings per job category ===")
    print(counts.to_string())
    print(f"\nTotal postings: {len(df)}")
    print(analysis.group_counts(df).to_string())
    plots.job_counts_chart(counts)
    plt.show()


def show_skills(df):
    category = choose_category(df)
    percentages, n_postings = analysis.top_skills(df, category, n=12)
    print(f"\n=== {category}: top 12 required skills ({n_postings} postings with a skills list) ===")
    print(percentages.round(1).to_string())
    plots.top_skills_chart(percentages, category, n_postings)
    plt.show()


def show_qualifications(df):
    degrees = analysis.degree_table(df)
    print("\n=== Minimum degree mentioned (% of postings) ===")
    print(degrees.round(1).to_string())

    print("\n=== Master's/PhD share among postings that name a degree (%) ===")
    print(analysis.graduate_share(df).round(1).to_string())

    years = analysis.years_table(df)
    print("\n=== Years of experience required ===")
    print(years.to_string())

    plots.qualifications_chart(degrees, years)
    plt.show()


def show_salary(df):
    stats = analysis.salary_table(df)
    print(f"\n=== Annual salary by job category (USD, {int(stats['n'].sum())} postings) ===")
    print(stats.to_string())
    plots.salary_boxplot(df, stats)
    plt.show()


def show_work_model(df):
    table = analysis.work_model_table(df)
    print("\n=== Work model (% of postings) ===")
    print(table.round(1).to_string())
    plots.work_model_chart(table)
    plt.show()


ACTIONS = {
    "1": show_job_demand,
    "2": show_skills,
    "3": show_qualifications,
    "4": show_salary,
    "5": show_work_model,
}


def main():
    df = analysis.load_data()
    print(f"Loaded {len(df)} postings.")
    while True:
        print(MENU)
        choice = input("Enter a menu number: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = ACTIONS.get(choice)
        if action:
            action(df)
        else:
            print("Please enter a valid number.")


if __name__ == "__main__":
    main()
