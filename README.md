# What Skills Do Employers Want?

**Analyzing the U.S. AI, Data Science and Tech job market with real-world job postings**
CIS359 Final Project

This project analyzes about 1,600 U.S. tech job postings to show which technical skills,
degrees, experience levels, salaries and work models employers ask for. AI / Data roles
(Data Analyst, Data Scientist, Data Engineer, ML / AI Engineer) are compared with other
tech roles (Software Engineer, DevOps / Cloud, Cybersecurity, IT Support / Admin).

**Live dashboard:** https://jungyunshin.github.io/CIS359_Final_Project/

## Highlights

- Python is the common core of data roles: it appears in 92% of Data Scientist postings, while Data Analyst postings lean on SQL (82%) and BI tools (Power BI, Tableau, Excel).
- ML / AI Engineer postings stand out for LLM / GenAI skills (53%) and the highest median posted salary (about $195K).
- Among postings that name a degree, a Master's or PhD is most common for Data Scientist (44%); most other roles ask for a Bachelor's or less.
- Entry-level and intern postings are only about 5% of the postings that state an experience level.

## Project structure

```
config.py            paths, job-category rules, skill list, regexes
clean_data.py        step 1: raw dataset -> data/us_tech_jobs.csv
analysis.py          tables for every analysis (no plotting)
plots.py             chart functions
main.py              interactive menu (tables + charts)
generate_figures.py  saves all charts to figures/ and tables to data/summary/
build_html.py        builds the web dashboard docs/index.html
templates/           HTML template used by build_html.py
exploration/         scripts used to inspect the raw data and choose job categories
data/                cleaned dataset and summary tables
figures/             generated charts
docs/                web dashboard (GitHub Pages)
```

## Run it

```bash
pip install -r requirements.txt

python main.py              # interactive explorer (data/us_tech_jobs.csv is included)
python generate_figures.py  # regenerate charts and summary tables
python build_html.py        # regenerate the web dashboard

python clean_data.py        # optional: rebuild the cleaned dataset from Hugging Face
```

## Publish the dashboard (GitHub Pages)

Push this folder to GitHub, then open **Settings -> Pages**, choose
**Deploy from a branch**, branch `main`, folder `/docs`.

## Data

[NextGig - Multi-ATS Job Postings Snapshot (June 2026)](https://huggingface.co/datasets/NextGig-Rocks/global-job-postings-multi-ats),
licensed CC BY 4.0. The data in this repository is a filtered and processed version
(U.S. postings, AI / tech roles only, duplicates removed, salary converted to USD per year).

## Limitations

- Skills and qualifications in the source data were extracted by an LLM, and job descriptions are LLM-written summaries rather than the original text.
- Job categories are assigned by title keywords, so some postings may be misclassified.
- Salary is available only for postings that disclose it, and the analysis uses the midpoint of the posted range. Remote-vs-on-site salary differences are not controlled for job type.
- Degree and years of experience are read from the minimum-qualifications text; the first "N years" mention is used, which may refer to a specific skill.
- The data is a single snapshot, so no time trends are analyzed.
