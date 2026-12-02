# Project 4: Data Job Salary Analysis

**Business question:** What do data roles pay, and how do experience, location and role change it (focus: Data Analyst)?

**Data:** "Data Science Job Salaries" from Kaggle: 607 salary records for data roles, 2020-2022 (`data/ds_salaries.csv`).
After cleaning, **546 full-time records** are analysed. This is a small dataset, so group sizes are shown next to the results.

**Tools:** Python (pandas, matplotlib) and Excel.

![Salary by title](output/charts/salary_by_title.png)

## Key findings
1. Overall median salary (full-time) is **$100,000**.
2. The **Data Analyst median is $90,000, ranking #5 of 7 roles** that have at least 10 records. Data Architect ($180K) and
   Data Science Manager ($156K) earn most; Data Engineer ($103K) and Data Scientist ($100K) are close above Data Analyst.
3. **Experience matters most from mid to senior:** Data Analyst median pay is **$60K for Entry (11 records), $64K for Mid
   (28) and $112K for Senior (40)**, so Senior earns about 76% more than Mid. Entry and Mid are almost the same in this data.
4. **Location is a large factor:** the US has a median of **$135K** (309 records) versus $82K in Canada, $79K in Germany,
   $79K in the UK and $23K in India. A US Data Analyst has a median of **$106K**.
5. **Remote work shows no clear premium or penalty.** Among US Data Analysts, on-site pays $111K (12 records) and fully
   remote $106K (46 records), a gap too small and too uncertain to call a real difference. The overall figures by work style
   (Remote $113K, On-site $99K, Hybrid $71K) mix countries and roles, so they should not be read as an effect of remote work.
6. Medians rose from 2020 to 2022 ($78K to $120K), but 2020 has only 68 records versus 274 in 2022 and the mix of roles and
   countries differs, so this is **not a reliable measure of pay growth**.

## Takeaway for a new data analyst
Pay depends most on country and seniority. The step from Mid to Senior is where Data Analyst pay jumps. Moving toward
Data Engineer or Data Scientist adds roughly $10-13K at the median in this data.

## What is in this folder
| Path | What it is |
|---|---|
| `data/ds_salaries.csv` | The Kaggle dataset |
| `scripts/analyze.py` | Cleans, analyses, makes charts and the Excel dashboard |
| `output/dashboard.xlsx` | Excel dashboard with 4 charts and a live median formula |
| `output/*.csv`, `output/charts/` | Summary tables and PNG charts |
| `output/findings.md` | Findings and cleaning log, written automatically |

## How to run
```bash
py -m pip install -r ../requirements.txt
py scripts/analyze.py
```

## Decisions and why
- **Used the median, not the mean,** because a few very high salaries pull an average up but barely move a median.
- **Kept full-time roles only** (dropped 19 part-time, contract and freelance records), because their pay is not comparable with a full-time annual salary.
- **Removed 42 rows that were identical on every column.** The file has no employee ID, so they could be different people
  with the same details rather than copies. To check, I compared the results with and without them: the Data Analyst median
  is $90,660 vs $90,000, the US Data Analyst median is unchanged ($106,260) and the overall median moves from $104K to $100K,
  so the conclusions do not depend on this choice.
- **Kept the 5 salaries above $411K** (up to $600K) after checking them: they are leadership and senior roles, not typing mistakes, and medians are barely affected by them.
- **Set a minimum group size** (10 records for a job title, 5 for an experience level, 15 for a country) so tiny groups do not look like trends. For example, there are only 2 executive Data Analysts, so that level is not shown.
- **Compared like with like** (US Data Analysts only) before talking about remote work, because country and role also change pay.
- **Limits:** this is a small sample that is not necessarily representative of the whole market, and it covers only 2020-2022. It describes these records, not all data jobs.
