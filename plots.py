"""Chart functions. Each one returns a matplotlib Figure and never shows or saves it.

`main.py` shows the figures on screen, `generate_figures.py` saves them as PNG files.
"""

import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

from config import WORK_MODELS

BLUE = "#4c72b0"
TEAL = "#2a9d8f"
WORK_MODEL_COLORS = ["#2a9d8f", "#e9c46a", "#e76f51"]  # Remote, Hybrid, On-site


def _legend_outside(ax):
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left")


def job_counts_chart(counts):
    """Bar chart of postings per job category."""
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(x=counts.values, y=counts.index, color=BLUE, ax=ax)
    ax.set_title("Job Postings by Category (U.S.)")
    ax.set_xlabel("Number of postings")
    ax.set_ylabel("")
    fig.tight_layout()
    return fig


def top_skills_chart(percentages, category, n_postings):
    """Bar chart of the most requested skills for one category."""
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.barplot(x=percentages.values, y=percentages.index, color=TEAL, ax=ax)
    ax.set_title(f"Top Skills for {category} (% of postings, n={n_postings})")
    ax.set_xlabel("% of postings requiring the skill")
    ax.set_ylabel("")
    fig.tight_layout()
    return fig


def skill_heatmap(matrix):
    """Heatmap: skills (rows) x job categories (columns)."""
    fig, ax = plt.subplots(figsize=(11, 13))
    sns.heatmap(matrix, annot=True, fmt=".0f", cmap="YlGnBu",
                cbar_kws={"label": "% of postings"}, ax=ax)
    ax.set_title("Required Skills by Job Category (% of postings)")
    ax.set_xlabel("")
    ax.set_ylabel("")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout()
    return fig


def skill_group_chart(group_matrix, top_n=15):
    """Side-by-side bars: top skills of AI / Data jobs vs Other Tech jobs."""
    top = group_matrix["AI / Data"].sort_values(ascending=False, kind="stable").head(top_n).index
    long = (group_matrix.loc[top].reset_index()
            .melt(id_vars="index", var_name="Group", value_name="Percent"))
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.barplot(data=long, y="index", x="Percent", hue="Group", ax=ax)
    ax.set_title("Top Skills: AI / Data vs Other Tech Jobs")
    ax.set_xlabel("% of postings requiring the skill")
    ax.set_ylabel("")
    fig.tight_layout()
    return fig


def _degree_bars(ax, degrees):
    degrees.plot(kind="barh", stacked=True, ax=ax, colormap="viridis")
    ax.set_title("Minimum Degree Mentioned in Job Postings (%)")
    ax.set_xlabel("% of postings")
    ax.set_ylabel("")
    ax.invert_yaxis()


def _years_bars(ax, years):
    ax.barh(years.index, years["median"], color=BLUE)
    ax.invert_yaxis()
    ax.set_title("Median Years of Experience Required")
    ax.set_xlabel("years")


def education_chart(degrees):
    """Stacked bars: minimum degree mentioned, per category."""
    fig, ax = plt.subplots(figsize=(10, 6))
    _degree_bars(ax, degrees)
    _legend_outside(ax)
    fig.tight_layout()
    return fig


def years_chart(years):
    """Bars: median years of experience required, per category."""
    fig, ax = plt.subplots(figsize=(9, 6))
    _years_bars(ax, years)
    fig.tight_layout()
    return fig


def qualifications_chart(degrees, years):
    """Degree and experience charts side by side (used by the interactive menu)."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 6))
    _degree_bars(left, degrees)
    left.legend(fontsize=8, loc="lower right")
    _years_bars(right, years)
    fig.tight_layout()
    return fig


def experience_level_chart(levels):
    """Stacked bars: experience-level mix (Entry / Mid / Senior ...), per category."""
    fig, ax = plt.subplots(figsize=(10, 6))
    levels.plot(kind="barh", stacked=True, ax=ax, colormap="coolwarm")
    ax.set_title("Experience Level Distribution (%)")
    ax.set_xlabel("% of postings")
    ax.set_ylabel("")
    ax.invert_yaxis()
    _legend_outside(ax)
    fig.tight_layout()
    return fig


def salary_boxplot(df, stats):
    """Box plot of annual salary per category, sorted by median salary."""
    postings = df.dropna(subset=["salary_annual"])
    order = stats["median"].sort_values(ascending=False).index.tolist()
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.boxplot(data=postings, y="job_category", x="salary_annual", order=order,
                showfliers=False, color="#9ecae1", ax=ax)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{c} (n={int(stats.loc[c, 'n'])})" for c in order])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"${x / 1000:.0f}K"))
    ax.set_title("Annual Salary by Job Category (posted salary midpoint)")
    ax.set_xlabel("Annual salary (USD)")
    ax.set_ylabel("")
    fig.tight_layout()
    return fig


def work_model_chart(table):
    """Stacked bars: Remote / Hybrid / On-site share, per category."""
    colors = [WORK_MODEL_COLORS[WORK_MODELS.index(c)] for c in table.columns]
    fig, ax = plt.subplots(figsize=(10, 6))
    table.plot(kind="barh", stacked=True, ax=ax, color=colors)
    ax.set_title("Work Model by Job Category (%)")
    ax.set_xlabel("% of postings")
    ax.set_ylabel("")
    ax.invert_yaxis()
    _legend_outside(ax)
    fig.tight_layout()
    return fig
