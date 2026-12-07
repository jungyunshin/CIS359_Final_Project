"""Shared configuration for the CIS359 final project.

Everything that is used by more than one script lives here: file paths, the
job-category rules, the skill dictionary, and the regular expressions that read
degrees and years of experience from posting text.
"""

from pathlib import Path

# --------------------------------------------------------------------------- paths
# Paths are resolved relative to this file, so the scripts work no matter which
# folder they are launched from.
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SUMMARY_DIR = DATA_DIR / "summary"
FIGURES_DIR = BASE_DIR / "figures"
DOCS_DIR = BASE_DIR / "docs"
TEMPLATE_PATH = BASE_DIR / "templates" / "dashboard.html"

RAW_DATASET_URL = (
    "hf://datasets/NextGig-Rocks/global-job-postings-multi-ats/"
    "nextgig_jobs_2026-06.parquet"
)
CLEAN_DATA_PATH = DATA_DIR / "us_tech_jobs.csv"

# ------------------------------------------------------- U.S. posting detection
# The raw data spells the United States in several ways.
US_COUNTRY_NAMES = ["usa", "united states", "us", "united states of america", "u.s.", "u.s.a."]
# Used for postings whose `country` is empty but whose location text mentions the U.S.
US_LOCATION_PATTERN = r"(?i:United States)|\bUSA\b|\bUS\b"

# ------------------------------------------------------------ job classification
# Titles matching this pattern are never classified (non-tech roles that happen to
# contain words such as "data" or "security").
NOISE_PATTERN = (
    r"data center|data entry|lab(?:oratory)? scientist|environmental scientist"
    r"|medical|nurse|clinical|counsel|attorney|product manager|hr helpdesk"
    r"|\bcdl\b|truck driver|load driver"
)

ML_AI_PATTERN = (
    r"(?:machine learning|\bml\b|\bai\b|artificial intelligence|genai|generative ai|applied)"
    r"\s+(?:research\s+)?(?:engineer|scientist|researcher|developer)"
)

# (category, group, title pattern). The FIRST matching rule wins, so the AI / Data
# categories are listed before the broader "Other Tech" ones.
JOB_CATEGORY_RULES = [
    # --- AI / Data ---
    ("Data Scientist", "AI / Data", r"data scientist"),
    ("Data Engineer", "AI / Data",
     r"data (?:analytics )?engineer|analytics engineer|data platform|data infrastructure"),
    ("ML / AI Engineer", "AI / Data", ML_AI_PATTERN),
    ("Data Analyst", "AI / Data",
     r"data analyst|business intelligence|\bbi (?:analyst|developer|engineer)"),
    # --- Other Tech ---
    ("Cybersecurity", "Other Tech",
     r"cyber|security (?:engineer|analyst|architect)|information security|infosec|penetration"),
    ("DevOps / Cloud", "Other Tech",
     r"devops|site reliability|\bsre\b|cloud (?:engineer|architect)|platform engineer"
     r"|infrastructure engineer|observability engineer"),
    ("IT Support / Admin", "Other Tech",
     r"it support|help ?desk|systems? administrator|network administrator|database administrator"
     r"|technical support|\bit (?:technician|specialist)|desktop support"),
    ("Software Engineer", "Other Tech",
     r"software (?:engineer|developer)|full[- ]?stack"
     r"|(?:front|back)[- ]?end (?:\w+ ){0,2}?(?:engineer|developer)"
     r"|web developer|mobile (?:engineer|developer)|\b(?:ios|android) (?:engineer|developer)"
     r"|application developer|programmer"),
]

# Order used on every chart and table (AI / Data first, then Other Tech).
CATEGORY_ORDER = [
    "Data Analyst", "Data Scientist", "Data Engineer", "ML / AI Engineer",
    "Software Engineer", "DevOps / Cloud", "Cybersecurity", "IT Support / Admin",
]

# --------------------------------------------------------------------- salary
# Multipliers that turn one pay unit into a yearly amount.
SALARY_UNIT_TO_ANNUAL = {
    "hour": 2080, "hourly": 2080,          # 40 hours x 52 weeks
    "day": 260, "daily": 260,              # working days per year
    "week": 52, "weekly": 52,
    "month": 12, "monthly": 12,
    "year": 1, "yearly": 1, "annual": 1, "annually": 1, "per annum": 1,
}
HOURS_PER_YEAR = 2080
# When the pay unit is missing: amounts >= this are assumed yearly, smaller ones hourly.
UNIT_GUESS_THRESHOLD = 1000
# Annual salaries outside this range are treated as data errors.
SALARY_VALID_RANGE = (20_000, 600_000)

# --------------------------------------------------------------------- skills
# skill name -> (regular expression, case_sensitive).
# The regexes run on the posting's skills joined as "skill1 | skill2 | ...".
SKILLS = {
    "Python": (r"\bpython\b", False),
    "SQL": (r"(?<!no)sql", False),                       # matches PostgreSQL / MySQL, not NoSQL
    "R": (r"(?<![A-Za-z0-9+#.])R(?![A-Za-z0-9+#])", True),  # the letter R on its own
    "Java": (r"\bjava\b", False),
    "JavaScript/TypeScript": (r"javascript|typescript", False),
    "C++": (r"c\+\+", False),
    "C#": (r"c#", False),
    "Go": (r"(?:^|\| )Go(?= \||$)", True),               # exact "Go" entry, not the word "go"
    "React": (r"\breact", False),
    "Machine Learning": (r"machine learning|\bml\b", False),
    "Deep Learning": (r"deep learning", False),
    "NLP": (r"\bnlp\b|natural language processing", False),
    "LLM / GenAI": (r"\bllms?\b|large language model|generative ai|\bgenai\b", False),
    "TensorFlow": (r"tensorflow", False),
    "PyTorch": (r"pytorch", False),
    "MLOps": (r"mlops", False),
    "Statistics": (r"statistic", False),
    "Spark": (r"spark", False),
    "Hadoop": (r"hadoop", False),
    "Kafka": (r"kafka", False),
    "Airflow": (r"airflow", False),
    "dbt": (r"\bdbt\b", False),
    "ETL/ELT": (r"\betl\b|\belt\b", False),
    "Snowflake": (r"snowflake", False),
    "Databricks": (r"databricks", False),
    "Tableau": (r"tableau", False),
    "Power BI": (r"power ?bi", False),
    "Data Visualization": (r"data visuali[sz]ation", False),
    "Excel": (r"excel", False),
    "AWS": (r"\baws\b|amazon web services", False),
    "Azure": (r"azure", False),
    "GCP": (r"\bgcp\b|google cloud", False),
    "Docker": (r"docker", False),
    "Kubernetes": (r"kubernetes|\bk8s\b", False),
    "Terraform": (r"terraform", False),
    "Ansible": (r"ansible", False),
    "CI/CD": (r"ci/cd|continuous integration", False),
    "Git": (r"\bgit\b|github|gitlab", False),
    "Linux": (r"linux", False),
    "Agile/Scrum": (r"agile|scrum", False),
}

# --------------------------------------------------------------- qualifications
# Listed from the lowest to the highest degree: the first match is treated as the
# minimum requirement (e.g. "Bachelor's required, PhD preferred" -> Bachelor's).
DEGREE_RULES = [
    ("High school / Associate", r"high school|\bged\b|associate'?s?\s+degree"),
    ("Bachelor's",
     r"bachelor|\bb\.s\.|\bbs\b|\bb\.a\.|undergraduate degree|four[- ]year degree"
     r"|4[- ]year degree|college degree"),
    ("Master's",
     r"master[’']?s\b|master(?:[’']?s)? (?:of|degree)|\bm\.s\.|\bmsc\b|\bmba\b"
     r"|graduate degree|advanced degree"),
    ("PhD", r"ph\.?d|doctorate|doctoral"),
]
NO_DEGREE_LABEL = "Not mentioned"
DEGREE_COLUMNS = [name for name, _ in DEGREE_RULES] + [NO_DEGREE_LABEL]
GRADUATE_DEGREES = ["Master's", "PhD"]

# First "N years" / "N+ years" / "N-M years" mention in the qualification text.
YEARS_PATTERN = r"(\d{1,2})\s*(?:\+|-\s*\d{1,2}|to\s*\d{1,2})?\s*(?:years?|yrs?)"
MAX_PLAUSIBLE_YEARS = 20  # larger numbers are usually not experience requirements

# ------------------------------------------------------------------ work model
WORK_MODELS = ["Remote", "Hybrid", "On-site"]
EXPERIENCE_LEVEL_ORDER = ["Intern", "Entry", "Mid", "Senior", "Lead", "Director", "Executive"]
