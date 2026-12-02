# Project 1: Sales Performance Dashboard

**Business question:** Which regions and product categories are most profitable, and do discounts hurt profit?

**Data:** "Sample Superstore" from Kaggle: 9,994 order lines from a US retailer, 2014-2017 (`data/superstore.csv`).

**Tools:** Python (pandas, matplotlib) for cleaning and analysis, Excel for the dashboard.

![Profit by discount](output/charts/profit_by_discount.png)

## Key findings
1. Total sales were **$2.30M** with **$286K** profit, an overall margin of **12.5%**.
2. **West** earns the most profit ($108K, 14.9% margin). **Central** earns the least ($40K, 7.9% margin) and is also the
   region that discounts the most (average discount **24.0%** vs 10.9-14.7% elsewhere).
3. **Discounts of 30% or more lose money.** Order lines at 15% or less average **+$67** profit, lines at 30% or more
   average **-$97**. Profit stays positive up to a 20% discount (the most common discount, on 3,657 lines) and is negative
   at every level from 30% upward. **19%** of all order lines lose money.
4. **Furniture** earns only a **2.5% margin** versus about 17% for Technology and Office Supplies. **Tables (-$17.7K),
   Bookcases (-$3.5K) and Supplies (-$1.2K)** lose money overall.
5. Sales peak in **November** ($352K) and **December** ($325K), with a second peak in September.

## Recommendation
Cap discounts at 20%. Review Central's discounting and the pricing of Tables and Bookcases: these changes target the
lines that lose money without touching the best sellers.

## What is in this folder
| Path | What it is |
|---|---|
| `data/superstore.csv` | The Kaggle dataset |
| `scripts/analyze.py` | Cleans, analyses, makes charts and the Excel dashboard |
| `output/dashboard.xlsx` | Excel dashboard: KPI cards with live formulas, 4 charts, summary and data sheets |
| `output/charts/` | PNG charts |
| `output/findings.md` | Findings and cleaning log, written automatically from the data |

## How to run
```bash
py -m pip install -r ../requirements.txt
py scripts/analyze.py
```

## Decisions and why
- **Parsed two date styles.** The file mixes `11-08-2016` and `4/15/2017`. I read both month-first and checked that every
  order then ships 0-7 days after it was placed. Reading the dashed ones day-first would have produced orders that ship
  before they were placed.
- **Used profit margin (profit / sales), not only profit,** because a big region can still be a weak one (Central has
  $501K of sales but only a 7.9% margin).
- **Compared average profit per order line by discount level** to test the "do discounts hurt profit?" hypothesis directly.
- **Checked for duplicates, blank values and inconsistent text** (this dataset turned out to be clean, which is why the cleaning log reports zero for these).
- **Charts highlight one bar and use red for losses** so the message is visible in a few seconds.
