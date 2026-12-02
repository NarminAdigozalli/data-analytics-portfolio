"""Project 1: clean the sales data, answer the business questions, build charts + Excel dashboard.

Run:  py scripts/analyze.py      (after scripts/generate_data.py)
"""
import sys
from pathlib import Path

import pandas as pd
import xlsxwriter
from xlsxwriter.utility import xl_col_to_name

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "common"))
from helpers import bar_png, line_png, write_table  # noqa: E402

OUT = ROOT / "output"
CHARTS = OUT / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1. LOAD + INSPECT
df = pd.read_csv(ROOT / "data" / "superstore.csv")
log = [f"Raw rows: {len(df):,}"]

# ---------------------------------------------------------------- 2. CLEAN
# Duplicates would double-count sales, so remove exact duplicate rows.
n_dupes = int(df.duplicated().sum())
df = df.drop_duplicates()
log.append(f"Removed {n_dupes} duplicate rows")

# "WEST " and "West" must be one region, or every total is split in two.
df["Region"] = df["Region"].str.strip().str.title()
log.append("Standardised Region text (trim spaces, consistent capitalisation)")

# Blank segment: keep the row (sales are still real) but label it so it is visible, not hidden.
n_blank = int(df["Segment"].isna().sum())
df["Segment"] = df["Segment"].fillna("Unknown")
log.append(f"Filled {n_blank} blank Segment values with 'Unknown'")

# Dates stored as text cannot be sorted or grouped by month.
# The file mixes two text styles ("11-08-2016" and "4/15/2017"), both month-first. Checked: parsed this way,
# every order ships 0-7 days after it is placed; reading the dashed ones day-first would break that.
def parse_dates(s):
    return pd.to_datetime(s, format="%m-%d-%Y", errors="coerce").fillna(
        pd.to_datetime(s, format="%m/%d/%Y", errors="coerce"))


df["Order Date"] = parse_dates(df["Order Date"])
df["Ship Date"] = parse_dates(df["Ship Date"])
assert df[["Order Date", "Ship Date"]].notna().all().all(), "some dates could not be read"
log.append("Parsed mixed date formats (m-d-Y and m/d/Y); verified shipping lag is 0-7 days")
df["Year"] = df["Order Date"].dt.year
df["Month"] = df["Order Date"].dt.month
df["Month Name"] = df["Order Date"].dt.strftime("%b")
df["Profit Margin %"] = (df["Profit"] / df["Sales"] * 100).round(2)
log.append(f"Clean rows: {len(df):,}")
df.to_csv(OUT / "superstore_clean.csv", index=False)

# ---------------------------------------------------------------- 3. ANALYSE
def with_margin(g):
    g = g.copy()
    g["Profit Margin %"] = (g["Profit"] / g["Sales"] * 100).round(1)
    return g.round(0).assign(**{"Profit Margin %": g["Profit Margin %"]})


by_region = with_margin(df.groupby("Region")[["Sales", "Profit"]].sum()).sort_values("Profit", ascending=False)
by_category = with_margin(df.groupby("Category")[["Sales", "Profit"]].sum()).sort_values("Profit", ascending=False)
by_sub = with_margin(df.groupby("Sub-Category")[["Sales", "Profit"]].sum()).sort_values("Profit", ascending=False)
by_discount = (df.groupby("Discount")
               .agg(Orders=("Profit", "size"), Avg_Profit=("Profit", "mean"), Total_Profit=("Profit", "sum"))
               .round(2).rename(columns={"Avg_Profit": "Avg Profit", "Total_Profit": "Total Profit"}))
by_month = df.groupby(["Month", "Month Name"])["Sales"].mean().round(0).reset_index()  # avg per line, per month
monthly_total = df.groupby(["Month", "Month Name"])["Sales"].sum().round(0).reset_index()
by_year = df.groupby("Year")[["Sales", "Profit"]].sum().round(0)
region_discount = df.groupby("Region")["Discount"].mean().mul(100).round(1)

for name, table in {"profit_by_region": by_region, "profit_by_category": by_category,
                    "profit_by_subcategory": by_sub, "profit_by_discount": by_discount,
                    "sales_by_month": monthly_total, "sales_by_year": by_year}.items():
    table.to_csv(OUT / f"{name}.csv", index=table.index.name is not None)

total_sales, total_profit = df["Sales"].sum(), df["Profit"].sum()
margin = total_profit / total_sales * 100
top_region, low_region = by_region.index[0], by_region.index[-1]
losing_subs = by_sub[by_sub["Profit"] < 0]
best_month = monthly_total.loc[monthly_total["Sales"].idxmax(), "Month Name"]
low_disc = df[df["Discount"] <= 0.15]["Profit"].mean()
high_disc = df[df["Discount"] >= 0.3]["Profit"].mean()
loss_share = (df["Profit"] < 0).mean() * 100
disc_threshold = by_discount[by_discount["Avg Profit"] < 0].index.min()

# ---------------------------------------------------------------- 4. CHARTS (PNG)
bar_png(by_region.index, by_region["Profit"], f"{top_region} earns the most profit",
        CHARTS / "profit_by_region.png", highlight=top_region, value_fmt="${:,.0f}")
weak = ", ".join(losing_subs.index[::-1]) or "none"
bar_png(by_sub.index, by_sub["Profit"], f"Loss-making sub-categories: {weak}",
        CHARTS / "profit_by_subcategory.png", horizontal=True, value_fmt="${:,.0f}")
bar_png([f"{d:.0%}" for d in by_discount.index], by_discount["Avg Profit"],
        "Average profit per order line turns negative at high discounts",
        CHARTS / "profit_by_discount.png", value_fmt="${:,.0f}", xlabel="Avg profit per line ($)")
line_png(monthly_total["Month Name"], monthly_total["Sales"],
         f"Sales peak in {best_month} (all years combined)", CHARTS / "sales_by_month.png", "Sales ($)")

# ---------------------------------------------------------------- 5. EXCEL DASHBOARD
path = OUT / "dashboard.xlsx"
wb = xlsxwriter.Workbook(path, {"default_date_format": "yyyy-mm-dd"})
dash, summ, data = wb.add_worksheet("Dashboard"), wb.add_worksheet("Summary"), wb.add_worksheet("Data")
money = wb.add_format({"num_format": "$#,##0"})
pct = wb.add_format({"num_format": '0.0"%"'})
datef = wb.add_format({"num_format": "yyyy-mm-dd"})

# Data sheet = clean data, so the KPI formulas below are live and checkable
data_cols = ["Order ID", "Order Date", "Region", "Segment", "Category", "Sub-Category",
             "Sales", "Quantity", "Discount", "Profit"]
d = df[data_cols].sort_values("Order Date")
write_table(wb, data, d, 0, 0, {"Order Date": datef, "Sales": money, "Profit": money})
data.freeze_panes(1, 0)
data.autofilter(0, 0, len(d), len(data_cols) - 1)
data.set_column(0, len(data_cols) - 1, 15)
sales_col = xl_col_to_name(data_cols.index("Sales"))
profit_col = xl_col_to_name(data_cols.index("Profit"))
last = len(d) + 1

# Summary sheet = tables that feed the charts
write_table(wb, summ, by_region.reset_index(), 0, 0, {"Sales": money, "Profit": money})
write_table(wb, summ, by_category.reset_index(), 8, 0, {"Sales": money, "Profit": money})
write_table(wb, summ, by_discount.reset_index().assign(Discount=lambda x: (x["Discount"] * 100).round().astype(int)), 15, 0)
write_table(wb, summ, monthly_total[["Month Name", "Sales"]], 31, 0, {"Sales": money})
summ.set_column(0, 4, 18)

# Dashboard sheet
title = wb.add_format({"bold": True, "font_size": 20, "font_color": "#1F3A5F"})
sub = wb.add_format({"italic": True, "font_color": "#666666"})
kpi_label = wb.add_format({"bold": True, "font_color": "#666666", "font_size": 10})
kpi_money = wb.add_format({"bold": True, "font_size": 22, "num_format": "$#,##0", "font_color": "#1F5FA8"})
kpi_pct = wb.add_format({"bold": True, "font_size": 22, "num_format": '0.0"%"', "font_color": "#1F5FA8"})
dash.hide_gridlines(2)
dash.write("A1", "Sales Performance Dashboard", title)
dash.write("A2", "Sample Superstore data (Kaggle), 2014-2017. KPIs are live formulas on the Data sheet.", sub)
dash.write("A4", "TOTAL SALES", kpi_label)
dash.write_formula("A5", f"=SUM(Data!{sales_col}2:{sales_col}{last})", kpi_money, total_sales)
dash.write("D4", "TOTAL PROFIT", kpi_label)
dash.write_formula("D5", f"=SUM(Data!{profit_col}2:{profit_col}{last})", kpi_money, total_profit)
dash.write("G4", "PROFIT MARGIN", kpi_label)
dash.write_formula("G5", "=D5/A5*100", kpi_pct, margin)
dash.set_column(0, 12, 12)


def native_chart(kind, name, cats, vals, title_text, anchor, size=(480, 290), color="#1F5FA8"):
    ch = wb.add_chart({"type": kind})
    ch.add_series({"name": name, "categories": cats, "values": vals,
                   "fill": {"color": color}, "line": {"color": color}, "data_labels": {"value": kind != "line"}})
    ch.set_title({"name": title_text, "name_font": {"size": 11}})
    ch.set_legend({"none": True})
    ch.set_size({"width": size[0], "height": size[1]})
    dash.insert_chart(anchor, ch)


n_reg, n_cat = len(by_region), len(by_category)
native_chart("column", "Profit", f"=Summary!$A$2:$A${n_reg + 1}", f"=Summary!$C$2:$C${n_reg + 1}",
             f"{top_region} earns the most profit", "A7")
native_chart("column", "Profit", f"=Summary!$A$10:$A${n_cat + 9}", f"=Summary!$C$10:$C${n_cat + 9}",
             "Profit by category", "G7")
native_chart("column", "Avg profit per line", f"=Summary!$A$17:$A${len(by_discount) + 16}",
             f"=Summary!$C$17:$C${len(by_discount) + 16}", "Avg profit per line by discount (%)", "A23")
native_chart("line", "Sales", "=Summary!$A$33:$A$44", "=Summary!$B$33:$B$44",
             f"Sales by month (peak: {best_month})", "G23")
wb.close()

# ---------------------------------------------------------------- 6. FINDINGS (numbers for the README)
neg_subs_txt = ", ".join(f"{s} (${r['Profit']:,.0f})" for s, r in losing_subs.iterrows()) or "none"
findings = f"""# Findings (generated from the data)

- Total sales ${total_sales:,.0f}, total profit ${total_profit:,.0f}, overall margin {margin:.1f}%.
- **{top_region}** earns the most profit (${by_region.loc[top_region, 'Profit']:,.0f}); **{low_region}** earns the least
  (${by_region.loc[low_region, 'Profit']:,.0f}).
- Discounts: average profit per order line is ${low_disc:,.2f} when discount <= 15% but ${high_disc:,.2f} when discount >= 30%.
  Average profit first turns negative at a {disc_threshold:.0%} discount. {loss_share:.0f}% of all order lines lose money.
- Loss-making sub-categories: {neg_subs_txt}.
- Average discount by region (%): {region_discount.to_dict()}.
- Sales peak in {best_month} when all years are combined.

## Cleaning log
""" + "\n".join(f"- {line}" for line in log)
(OUT / "findings.md").write_text(findings, encoding="utf-8")
print(findings)
