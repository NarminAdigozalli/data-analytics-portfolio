# Project 3: Netflix Catalogue Trends

**Business question:** How has the Netflix catalogue changed over time, and which countries and genres dominate?

**Data:** "Netflix Movies and TV Shows" from Kaggle: 8,807 titles available on Netflix, added up to 2021 (`data/netflix_titles.csv`).

**Tools:** Python (pandas, matplotlib) and Excel.

![Titles added per year](output/charts/titles_per_year.png)

## Key findings
1. The catalogue is **70% movies and 30% TV shows** (8,807 titles).
2. Titles added per year grew from **429 in 2016 to a peak of 2,016 in 2019**, then fell: 1,879 in 2020 and 1,498 in 2021
   (the data stops partway through 2021, so that year is incomplete).
3. The **TV share of new titles dropped from 41% in 2016 to a low of 25% in 2018**, then recovered to 34% by 2021.
4. Top countries: **United States (3,689), India (1,046), United Kingdom (804)**.
5. Biggest genres: **International Movies (2,752), Dramas (2,427) and Comedies (1,674)**.
6. **Classic Movies** have the longest runtime (119 min on average), **Documentaries** run 82 min and **Stand-Up Comedy** is shortest (67 min).
7. **67%** of TV shows have only one season, and 55% of titles were added within a year of their release.

## Recommendation
TV share fell while the catalogue grew fastest, then began to recover. Since two-thirds of shows stop at one season,
renewal decisions and keeping shows past season 1 are worth tracking. For Netflix's international strategy, India and the UK are
the next-largest sources of titles after the US.

## What is in this folder
| Path | What it is |
|---|---|
| `data/netflix_titles.csv` | The Kaggle dataset |
| `scripts/analyze.py` | Cleans, analyses, makes charts and the Excel dashboard |
| `output/dashboard.xlsx` | Excel dashboard with 4 charts |
| `output/*.csv`, `output/charts/` | Summary tables and PNG charts |
| `output/findings.md` | Findings and cleaning log, written automatically |

## How to run
```bash
py -m pip install -r ../requirements.txt
py scripts/analyze.py
```

## Decisions and why
- **Converted `date_added` from text to dates** to group by year. The 10 titles with no date are left out of year trends only.
- **Labelled the 831 missing countries "Unknown"** instead of deleting them (9% of the catalogue).
- **Fixed 3 rows entered one column too far left:** their runtime was in the `rating` column, so I moved it back to `duration`.
- **Split multi-value columns** ("Dramas, Comedies") so each genre and country is counted once per title. Without this, combinations would look like separate genres.
- **Split `duration` into minutes (movies) and seasons (TV)**, because "94 min" and "2 Seasons" cannot be compared.
- **Only used years with 100+ titles added in trend charts.** Before 2016 each year has fewer than 100 titles, so a share such as "1 TV show out of 2" would look like a 50% swing that means nothing.
- **Compared TV share, not counts,** because the catalogue grew overall, which would hide the shift.
- **Limits:** the data is a snapshot of what was on Netflix in 2021, so titles removed earlier are not in it. "Added per year" is therefore not the same as "produced per year".
