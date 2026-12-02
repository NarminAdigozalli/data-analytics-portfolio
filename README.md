# Data Analytics Portfolio

Four data analysis projects on real public datasets. Each one covers cleaning, analysis, charts, an Excel dashboard and a
short written conclusion with a recommendation. Tools: **Python** (pandas, matplotlib), **SQL** (SQLite) and **Excel**.

| # | Project | Dataset (Kaggle) | Skills shown | Start here |
|---|---|---|---|---|
| 1 | **Sales Performance Dashboard**: which regions and products make profit, and how discounts hurt it | Sample Superstore (9,994 orders) | Data cleaning, groupby analysis, Excel dashboard with live formulas | [01-sales-dashboard](01-sales-dashboard/README.md) |
| 2 | **Customer Churn Analysis**: who leaves a telecom company and why | Telco Customer Churn (7,043 customers) | SQL (GROUP BY, CASE, HAVING, JOIN), rates vs counts, recommendations | [02-customer-churn](02-customer-churn/README.md) |
| 3 | **Netflix Catalogue Trends**: how the catalogue changed over time | Netflix Movies and TV Shows (8,807 titles) | Text and date cleaning, splitting multi-value columns, trend analysis | [03-netflix-trends](03-netflix-trends/README.md) |
| 4 | **Data Job Salary Analysis**: what data roles pay | Data Science Job Salaries (607 records) | Outlier checks, medians, fair comparisons, working with small samples | [04-job-market-salaries](04-job-market-salaries/README.md) |

## Highlights
- Discounts of 30% or more lose money on average, and Central is the weakest region because it discounts the most (Project 1).
- Month-to-month customers churn at 42.7% versus 2.8% on two-year contracts (Project 2).
- TV's share of new Netflix titles fell from 41% to 25%, then recovered to 34% (Project 3).
- US Data Analysts have a median salary around $106K, and pay jumps from Mid to Senior level (Project 4).

## Run everything
```bash
py -m pip install -r requirements.txt
py run_all.py
```
Each project writes its results to its own `output/` folder (open `dashboard.xlsx` in Excel). The datasets are already in each project's `data/` folder.

## Repository layout
```
common/             shared helper code (Excel writing, chart styling)
01-sales-dashboard/ 02-customer-churn/ 03-netflix-trends/ 04-job-market-salaries/
    scripts/        analyze.py (cleaning, analysis, charts, dashboard)
    data/           input CSV
    output/         cleaned data, summary tables, charts, dashboard.xlsx, findings.md
```

## Data sources
All four datasets come from [Kaggle](https://www.kaggle.com) and belong to their original authors; check each dataset's
page for its licence and terms. They are included here for reproducibility.
