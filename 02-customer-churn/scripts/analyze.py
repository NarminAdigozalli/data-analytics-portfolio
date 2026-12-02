"""Project 2: clean the churn data, answer business questions with SQL, build charts + Excel dashboard.

Run:  py scripts/analyze.py      (after scripts/generate_data.py)
"""
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd
from xlsxwriter.utility import xl_col_to_name

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "common"))
from helpers import bar_png, build_dashboard  # noqa: E402

OUT = ROOT / "output"
CHARTS = OUT / "charts"
RESULTS = OUT / "query_results"
for folder in (CHARTS, RESULTS):
    folder.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1. LOAD + CLEAN (pandas)
df = pd.read_csv(ROOT / "data" / "telco_churn.csv")
log = [f"Raw rows: {len(df):,}"]

n_dupes = int(df.duplicated().sum())
df = df.drop_duplicates()
log.append(f"Removed {n_dupes} duplicate rows")

# TotalCharges arrives as text, with a blank space for brand-new customers (tenure 0).
# Convert to number; a new customer has paid nothing yet, so 0 is the honest value.
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
n_blank = int(df["TotalCharges"].isna().sum())
df["TotalCharges"] = df["TotalCharges"].fillna(0)
log.append(f"Converted TotalCharges to numbers; set {n_blank} blank values (new customers) to 0")

df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)  # 1/0 so AVG() gives the churn rate in SQL
log.append(f"Clean rows: {len(df):,}")
df.to_csv(OUT / "telco_clean.csv", index=False)

# ---------------------------------------------------------------- 2. SQL (SQLite database)
db_path = OUT / "churn.db"
if db_path.exists():
    db_path.unlink()
con = sqlite3.connect(db_path)
df.to_sql("customers", con, index=False)
pd.DataFrame({"Contract": ["Month-to-month", "One year", "Two year"],
              "commitment_months": [1, 12, 24]}).to_sql("contract_lookup", con, index=False)

sql_text = (ROOT / "sql" / "queries.sql").read_text(encoding="utf-8")
results = {}
for block in re.split(r"^-- name: ", sql_text, flags=re.M)[1:]:
    name, _, body = block.partition("\n")
    query = "\n".join(l for l in body.splitlines() if not l.strip().startswith("--"))
    results[name.strip()] = pd.read_sql_query(query, con)
    results[name.strip()].to_csv(RESULTS / f"{name.strip()}.csv", index=False)
con.close()

# ---------------------------------------------------------------- 3. READ THE ANSWERS
overall = results["overall_churn"].iloc[0]
by_contract, by_tenure = results["churn_by_contract"], results["churn_by_tenure"]
by_internet, by_payment = results["churn_by_internet"], results["churn_by_payment"]
risky, lost = results["risky_segment"], results["revenue_at_risk"]
top_contract = by_contract.iloc[0]
low_contract = by_contract.iloc[-1]
top_internet = by_internet.iloc[0]
top_payment = by_payment.iloc[0]
rev_lost = lost["monthly_revenue_lost"].sum()
avg_churned = df.loc[df.ChurnFlag == 1, "MonthlyCharges"].mean()
avg_kept = df.loc[df.ChurnFlag == 0, "MonthlyCharges"].mean()

# ---------------------------------------------------------------- 4. CHARTS (PNG)
bar_png(by_contract["Contract"], by_contract["churn_rate_pct"],
        f"{top_contract['Contract']} customers churn most ({top_contract['churn_rate_pct']}%)",
        CHARTS / "churn_by_contract.png", highlight=top_contract["Contract"], value_fmt="{:.1f}%")
bar_png(by_tenure["tenure_band"], by_tenure["churn_rate_pct"], "Churn falls as customers stay longer",
        CHARTS / "churn_by_tenure.png", highlight=by_tenure.iloc[0]["tenure_band"], value_fmt="{:.1f}%")
bar_png(by_internet["InternetService"], by_internet["churn_rate_pct"],
        f"{top_internet['InternetService']} has the highest churn", CHARTS / "churn_by_internet.png",
        highlight=top_internet["InternetService"], value_fmt="{:.1f}%")
bar_png(by_payment["PaymentMethod"], by_payment["churn_rate_pct"],
        f"{top_payment['PaymentMethod']} users leave most", CHARTS / "churn_by_payment.png",
        highlight=top_payment["PaymentMethod"], value_fmt="{:.1f}%")

# ---------------------------------------------------------------- 5. EXCEL DASHBOARD
data_cols = ["customerID", "tenure", "InternetService", "Contract", "PaymentMethod",
             "MonthlyCharges", "Churn", "ChurnFlag"]
flag_col = xl_col_to_name(data_cols.index("ChurnFlag"))
last = len(df) + 1
build_dashboard(
    OUT / "dashboard.xlsx",
    "Customer Churn Dashboard",
    "Telco Customer Churn data (Kaggle, IBM sample). Churn rate is a live formula on the Data sheet.",
    kpis=[("Customers", int(overall["customers"]), "#,##0"),
          ("Churn rate", float(overall["churn_rate_pct"]), '0.0"%"',
           f"=AVERAGE(Data!{flag_col}2:{flag_col}{last})*100"),
          ("Monthly revenue lost", float(rev_lost), "$#,##0")],
    tables={"contract": by_contract, "tenure": by_tenure, "internet": by_internet, "payment": by_payment},
    charts=[
        {"table": "contract", "kind": "column", "cat": "Contract", "val": "churn_rate_pct",
         "title": "Churn rate (%) by contract"},
        {"table": "tenure", "kind": "column", "cat": "tenure_band", "val": "churn_rate_pct",
         "title": "Churn rate (%) by tenure"},
        {"table": "internet", "kind": "column", "cat": "InternetService", "val": "churn_rate_pct",
         "title": "Churn rate (%) by internet service"},
        {"table": "payment", "kind": "column", "cat": "PaymentMethod", "val": "churn_rate_pct",
         "title": "Churn rate (%) by payment method"},
    ],
    data=df[data_cols], data_formats=None,
)

# ---------------------------------------------------------------- 6. FINDINGS
r = risky.iloc[0]
findings = f"""# Findings (generated from the data)

- {int(overall['customers']):,} customers; **{overall['churn_rate_pct']}%** churned.
- **Contract:** {top_contract['Contract']} churn is {top_contract['churn_rate_pct']}% vs {low_contract['churn_rate_pct']}% for {low_contract['Contract']}.
- **Tenure:** churn is {by_tenure.iloc[0]['churn_rate_pct']}% in the first {by_tenure.iloc[0]['tenure_band']} and {by_tenure.iloc[-1]['churn_rate_pct']}% at {by_tenure.iloc[-1]['tenure_band']}.
- **Internet:** {top_internet['InternetService']} customers churn most ({top_internet['churn_rate_pct']}%).
- **Payment:** {top_payment['PaymentMethod']} has the highest churn ({top_payment['churn_rate_pct']}%).
- **Worst segment:** {r['Contract']} + {r['InternetService']} churns at {r['churn_rate_pct']}% ({int(r['customers'])} customers).
- Churned customers paid ${avg_churned:,.2f}/month on average vs ${avg_kept:,.2f} for retained customers.
- Churned customers represented ${rev_lost:,.0f} of monthly revenue.

## Cleaning log
""" + "\n".join(f"- {line}" for line in log)
(OUT / "findings.md").write_text(findings, encoding="utf-8")
print(findings)
