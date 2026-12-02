"""Project 4: clean the salary data, compare roles/levels/locations, build charts + Excel dashboard.

Run:  py scripts/analyze.py      (after scripts/generate_data.py)
"""
import sys
from pathlib import Path

import pandas as pd
from xlsxwriter.utility import xl_col_to_name

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "common"))
from helpers import bar_png, build_dashboard, line_png  # noqa: E402

OUT = ROOT / "output"
CHARTS = OUT / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1. LOAD + CLEAN
df = pd.read_csv(ROOT / "data" / "ds_salaries.csv")
log = [f"Raw rows: {len(df):,}"]
df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")])  # leftover row-number column

n_dupes = int(df.duplicated().sum())
df = df.drop_duplicates()
log.append(f"Removed {n_dupes} duplicate rows")

# Part-time, freelance and contract pay is not comparable with a full-time annual salary, so compare
# full-time roles only (96.9% of the records).
n_other = int((df["employment_type"] != "FT").sum())
df = df[df["employment_type"] == "FT"]
log.append(f"Kept full-time roles only (left out {n_other} part-time, contract and freelance records)")

# Whitespace in a title would split one role into two groups.
df["job_title"] = df["job_title"].str.strip()
log.append("Trimmed spaces in job_title")

# Short codes -> readable labels, so charts do not show "SE" or "EX".
df["experience_level"] = df["experience_level"].map(
    {"EN": "Entry", "MI": "Mid", "SE": "Senior", "EX": "Executive"})
df["company_size"] = df["company_size"].map({"S": "Small", "M": "Medium", "L": "Large"}).fillna("Unknown")
df["remote"] = df["remote_ratio"].map({0: "On-site", 50: "Hybrid", 100: "Remote"})
log.append("Mapped experience_level, company_size and remote_ratio codes to readable labels")

# Outlier check: flag salaries far above the rest (above Q3 + 3xIQR) and look at them before deciding.
q1, q3 = df["salary_in_usd"].quantile([0.25, 0.75])
upper = q3 + 3 * (q3 - q1)
high = df[df["salary_in_usd"] > upper]
# Kept on purpose: they are senior or leadership roles in large US companies, not typing mistakes
# (a typo would be wildly out of range, like a salary 1000x too big). Medians barely move because of them.
log.append(f"Checked outliers: {len(high)} salaries above ${upper:,.0f} (max ${df['salary_in_usd'].max():,.0f}) were kept as genuine; "
           "the analysis uses medians, which they barely affect")
log.append(f"Clean rows: {len(df):,}")
df.to_csv(OUT / "salaries_clean.csv", index=False)

# ---------------------------------------------------------------- 2. ANALYSE (median beats mean for pay: outliers matter less)
def med(group_col, frame=df):
    out = (frame.groupby(group_col)["salary_in_usd"].agg(["median", "size"]).round(0)
           .rename(columns={"median": "Median salary", "size": "Records"}).reset_index())
    return out.sort_values("Median salary", ascending=False)


# Small groups give unreliable medians (2 executives is not a trend), so each comparison has a minimum group size.
MIN_TITLE, MIN_LEVEL, MIN_COUNTRY = 10, 5, 15
by_title = med("job_title").query("Records >= @MIN_TITLE").rename(columns={"job_title": "Job title"})
order = ["Entry", "Mid", "Senior", "Executive"]
analysts = df[df["job_title"] == "Data Analyst"]
analyst_by_level = (med("experience_level", analysts).query("Records >= @MIN_LEVEL")
                    .set_index("experience_level").reindex(order).dropna().astype({"Records": int}).reset_index()
                    .rename(columns={"experience_level": "Level"}))
by_location = med("company_location").query("Records >= @MIN_COUNTRY").rename(columns={"company_location": "Country"})
by_remote = med("remote").rename(columns={"remote": "Work style"})
by_year = df.groupby("work_year")["salary_in_usd"].median().round(0).reset_index().rename(
    columns={"work_year": "Year", "salary_in_usd": "Median salary"})
# Is remote pay different once we compare like with like? Compare within level, not across everything.
us_analysts = analysts[analysts["company_location"] == "US"]
like_for_like = us_analysts.groupby("remote")["salary_in_usd"].agg(["median", "size"])
like_for_like = like_for_like[like_for_like["size"] >= 10]
remote_n = df["remote"].value_counts()

for name, tbl in {"salary_by_title": by_title, "analyst_salary_by_level": analyst_by_level,
                  "salary_by_country": by_location, "salary_by_work_style": by_remote,
                  "salary_by_year": by_year}.items():
    tbl.to_csv(OUT / f"{name}.csv", index=False)

median_all = df["salary_in_usd"].median()
an_med = analysts["salary_in_usd"].median()
top_title, low_title = by_title.iloc[0], by_title.iloc[-1]
rank = list(by_title["Job title"]).index("Data Analyst") + 1
us_an = analysts[analysts["company_location"] == "US"]["salary_in_usd"].median()
growth = (by_year["Median salary"].iloc[-1] / by_year["Median salary"].iloc[0] - 1) * 100
remote_gap = by_remote.set_index("Work style")["Median salary"]
year_n = df.groupby("work_year").size()

# ---------------------------------------------------------------- 3. CHARTS (PNG)
money = "${:,.0f}"
bar_png(by_title["Job title"], by_title["Median salary"],
        f"Data Analyst ranks #{rank} of {len(by_title)} roles on median pay",
        CHARTS / "salary_by_title.png", highlight="Data Analyst", horizontal=True, value_fmt=money)
bar_png(analyst_by_level["Level"], analyst_by_level["Median salary"],
        f"Data Analyst median pay by level (records: {', '.join(f'{l} {int(n)}' for l, n in zip(analyst_by_level['Level'], analyst_by_level['Records']))})",
        CHARTS / "analyst_salary_by_level.png", value_fmt=money)
bar_png(by_location["Country"], by_location["Median salary"], "Where the pay is highest (median, USD)",
        CHARTS / "salary_by_country.png", highlight=by_location.iloc[0]["Country"], value_fmt=money)
line_png(by_year["Year"], by_year["Median salary"], f"Median salary by year (records: {', '.join(str(int(n)) for n in year_n)}; not like-for-like)",
         CHARTS / "salary_by_year.png", "Median salary (USD)")

# ---------------------------------------------------------------- 4. EXCEL DASHBOARD
data_cols = ["work_year", "job_title", "experience_level", "company_location", "company_size", "remote",
             "salary_in_usd"]
sal_col = xl_col_to_name(data_cols.index("salary_in_usd"))
last = len(df) + 1
build_dashboard(
    OUT / "dashboard.xlsx",
    "Data Job Salary Dashboard",
    "Data Science Job Salaries (Kaggle), full-time roles, 2020-2022. Median salary is a live formula on the Data sheet.",
    kpis=[("Records", len(df), "#,##0"),
          ("Median salary", float(median_all), "$#,##0", f"=MEDIAN(Data!{sal_col}2:{sal_col}{last})"),
          ("Data Analyst median", float(an_med), "$#,##0")],
    tables={"title": by_title, "level": analyst_by_level, "country": by_location, "year": by_year},
    charts=[
        {"table": "title", "kind": "bar", "cat": "Job title", "val": "Median salary",
         "title": "Median salary by job title"},
        {"table": "level", "kind": "column", "cat": "Level", "val": "Median salary",
         "title": "Data Analyst median salary by level"},
        {"table": "country", "kind": "column", "cat": "Country", "val": "Median salary",
         "title": "Median salary by country"},
        {"table": "year", "kind": "line", "cat": "Year", "val": "Median salary", "title": "Median salary by year"},
    ],
    data=df[data_cols], data_formats=None,
)

# ---------------------------------------------------------------- 5. FINDINGS
lvl = analyst_by_level.set_index("Level")["Median salary"]
findings = f"""# Findings (generated from the data)

- {len(df):,} salary records; overall median ${median_all:,.0f}.
- **Data Analyst** median pay is ${an_med:,.0f}, ranking #{rank} of {len(by_title)} roles.
  Highest: {top_title['Job title']} (${top_title['Median salary']:,.0f}); lowest: {low_title['Job title']} (${low_title['Median salary']:,.0f}).
- Data Analyst pay by level (groups with {MIN_LEVEL}+ records): {', '.join(f'{k} ${v:,.0f}' for k, v in lvl.items())}.
- Highest-paying country (groups with {MIN_COUNTRY}+ records): {by_location.iloc[0]['Country']} (${by_location.iloc[0]['Median salary']:,.0f}); US Data Analyst median is ${us_an:,.0f}.
- Median salary by work style: {', '.join(f'{k} ${v:,.0f} (n={int(remote_n[k])})' for k, v in remote_gap.items())}.
  Comparing US Data Analysts only: {', '.join(f'{k} ${r["median"]:,.0f} (n={int(r["size"])})' for k, r in like_for_like.iterrows())}.
- Median salary changed {growth:+.0f}% between {int(by_year['Year'].iloc[0])} and {int(by_year['Year'].iloc[-1])}
  (records per year: {', '.join(f'{y}: {int(n)}' for y, n in year_n.items())}; different mixes of roles and countries, so not a like-for-like trend).

## Cleaning log
""" + "\n".join(f"- {line}" for line in log)
(OUT / "findings.md").write_text(findings, encoding="utf-8")
print(findings)
