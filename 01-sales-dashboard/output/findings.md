# Findings (generated from the data)

- Total sales $2,297,201, total profit $286,397, overall margin 12.5%.
- **West** earns the most profit ($108,418); **Central** earns the least
  ($39,706).
- Discounts: average profit per order line is $67.04 when discount <= 15% but $-97.18 when discount >= 30%.
  Average profit first turns negative at a 30% discount. 19% of all order lines lose money.
- Loss-making sub-categories: Supplies ($-1,189), Bookcases ($-3,473), Tables ($-17,725).
- Average discount by region (%): {'Central': 24.0, 'East': 14.5, 'South': 14.7, 'West': 10.9}.
- Sales peak in Nov when all years are combined.

## Cleaning log
- Raw rows: 9,994
- Removed 0 duplicate rows
- Standardised Region text (trim spaces, consistent capitalisation)
- Filled 0 blank Segment values with 'Unknown'
- Parsed mixed date formats (m-d-Y and m/d/Y); verified shipping lag is 0-7 days
- Clean rows: 9,994