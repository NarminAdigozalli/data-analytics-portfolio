# Findings (generated from the data)

- 546 salary records; overall median $100,000.
- **Data Analyst** median pay is $90,000, ranking #5 of 7 roles.
  Highest: Data Architect ($180,000); lowest: Research Scientist ($76,264).
- Data Analyst pay by level (groups with 5+ records): Entry $60,000, Mid $63,719, Senior $111,912.
- Highest-paying country (groups with 15+ records): US ($135,000); US Data Analyst median is $106,260.
- Median salary by work style: Remote $112,900 (n=335), On-site $98,579 (n=120), Hybrid $70,912 (n=91).
  Comparing US Data Analysts only: On-site $111,097 (n=12), Remote $105,630 (n=46).
- Median salary changed +53% between 2020 and 2022
  (records per year: 2020: 68, 2021: 204, 2022: 274; different mixes of roles and countries, so not a like-for-like trend).

## Cleaning log
- Raw rows: 607
- Removed 42 duplicate rows
- Kept full-time roles only (left out 19 part-time, contract and freelance records)
- Trimmed spaces in job_title
- Mapped experience_level, company_size and remote_ratio codes to readable labels
- Checked outliers: 5 salaries above $411,822 (max $600,000) were kept as genuine; the analysis uses medians, which they barely affect
- Clean rows: 546