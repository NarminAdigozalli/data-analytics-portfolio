# Project 2: Customer Churn Analysis (SQL)

**Business question:** Which customers leave a telecom company, and what should the business do about it?

**Data:** "Telco Customer Churn" from Kaggle (IBM sample data): 7,043 customers, 21 columns (`data/telco_churn.csv`).

**Tools:** SQL (SQLite) for the analysis, Python (pandas) for cleaning, Excel for the dashboard.

![Churn by contract](output/charts/churn_by_contract.png)

## Key findings
1. **26.5%** of the 7,043 customers churned.
2. **Contract is the strongest signal:** month-to-month customers churn at **42.7%**, one-year at 11.3% and two-year at **2.8%**.
3. **New customers leave first:** churn is **54.3%** in the first 5 months, falling to **9.6%** after 48 months.
4. **Fiber optic customers** churn at **41.9%** (DSL 19.0%, no internet 7.4%). Fiber is also the most expensive product ($91.50/month on average).
5. **Electronic check** payers churn at **45.3%**, versus 15-19% for every other payment method.
6. The worst segment is **month-to-month + fiber optic: 54.6% churn** (2,128 customers).
7. Churned customers paid more per month ($74 vs $61) and represented about **$139K of monthly revenue**, of which
   **87% ($121K) came from month-to-month customers**.

## Recommendation
- Offer discounts or perks that move month-to-month customers onto 12 or 24-month contracts.
- Focus onboarding and check-ins on the first 6 months, when churn is highest.
- Investigate fiber service quality and pricing, and the experience of paying by electronic check.

## What is in this folder
| Path | What it is |
|---|---|
| `sql/queries.sql` | 7 documented SQL queries (GROUP BY, CASE WHEN, HAVING, JOIN). Open `output/churn.db` in DB Browser for SQLite to run them yourself |
| `scripts/analyze.py` | Cleans data, loads SQLite, runs every query, makes charts and the dashboard |
| `output/query_results/` | One CSV per query |
| `output/dashboard.xlsx` | Excel dashboard with 4 charts and a live churn-rate formula |
| `output/findings.md` | Findings and cleaning log, written automatically |

## How to run
```bash
py -m pip install -r ../requirements.txt
py scripts/analyze.py
```

## Decisions and why
- **`TotalCharges` was stored as text, with a blank for 11 brand-new customers (tenure 0).** I converted it to numbers and set the blanks to 0, because those customers have not been billed yet.
- **Created a `ChurnFlag` column (1 or 0)** so `AVG(ChurnFlag)` gives the churn rate in one SQL expression.
- **Compared churn rates, not counts,** so groups of different sizes can be compared fairly.
- **Used `HAVING COUNT(*) >= 100`** so the "worst segment" is not a tiny group that looks extreme by chance.
- **Built a small `contract_lookup` table and used a JOIN** to attach the commitment length to the revenue-lost query.
- **Limits:** this shows which groups churn more, not why. The data is a snapshot, so the relationships may not be causes.
