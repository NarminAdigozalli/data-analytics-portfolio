"""Project 3: clean the streaming catalogue, find content trends, build charts + Excel dashboard.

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
df = pd.read_csv(ROOT / "data" / "netflix_titles.csv")
log = [f"Raw rows: {len(df):,}"]

n_dupes = int(df.duplicated().sum())
df = df.drop_duplicates()
log.append(f"Removed {n_dupes} duplicate rows")

# Text dates ("March 5, 2019") -> real dates so we can group by year.
df["date_added"] = pd.to_datetime(df["date_added"].str.strip(), format="%B %d, %Y", errors="coerce")
n_nodate = int(df["date_added"].isna().sum())
df["year_added"] = df["date_added"].dt.year
log.append(f"Converted date_added to dates; {n_nodate} rows have no date and are left out of year trends")

# Missing country/rating: keep the rows but label them, instead of silently dropping 8% of the catalogue.
n_nocountry = int(df["country"].isna().sum())
df["country"] = df["country"].fillna("Unknown")
df["rating"] = df["rating"].fillna("Unknown")
log.append(f"Labelled {n_nocountry} missing countries as 'Unknown'")

# A few rows were entered one column to the left: the runtime sits in `rating` and `duration` is empty.
misplaced = df["duration"].isna() & df["rating"].str.contains(r"^\d+ min$", na=False)
df.loc[misplaced, "duration"] = df.loc[misplaced, "rating"]
df.loc[misplaced, "rating"] = None
log.append(f"Moved {int(misplaced.sum())} runtimes that were typed into the rating column back to duration")

# duration is text ("94 min", "2 Seasons"): split into a number and keep movies/TV separate.
df["duration_value"] = df["duration"].str.extract(r"(\d+)").astype(float)
df["runtime_min"] = df["duration_value"].where(df["type"] == "Movie")
df["seasons"] = df["duration_value"].where(df["type"] == "TV Show")
log.append("Split duration into runtime_min (movies) and seasons (TV shows)")
log.append(f"Clean rows: {len(df):,}")
df.to_csv(OUT / "titles_clean.csv", index=False)

# Multi-value columns ("Dramas, Comedies") must be split so each genre/country is counted once per title.
genres = df.assign(genre=df["listed_in"].str.split(", ")).explode("genre")
countries = df.assign(c=df["country"].str.split(", ")).explode("c")
countries = countries[countries["c"] != "Unknown"]
log.append("Exploded genre and country lists so each value is counted individually")

# ---------------------------------------------------------------- 2. ANALYSE
per_year = df[df["year_added"].notna()].groupby("year_added").agg(
    Titles=("show_id", "size"),
    TV_share=("type", lambda s: (s == "TV Show").mean() * 100)).round(1)
per_year.index = per_year.index.astype(int)
per_year = per_year.reset_index().rename(columns={"year_added": "Year", "TV_share": "TV share %"})
# Years with only a handful of titles give wild percentages (1 TV show out of 2 = 50%), so trends use years with 100+ titles.
small_years = per_year.loc[per_year["Titles"] < 100, "Year"].tolist()
per_year = per_year[per_year["Titles"] >= 100].reset_index(drop=True)
log.append(f"Trend charts use only years with 100+ titles added (left out: {small_years})")

top_countries = countries["c"].value_counts().head(10).rename_axis("Country").reset_index(name="Titles")
top_genres = genres["genre"].value_counts().head(10).rename_axis("Genre").reset_index(name="Titles")

movie_genres = genres[genres["type"] == "Movie"]
runtime = (movie_genres.groupby("genre")["runtime_min"].agg(["mean", "size"])
           .query("size >= 100").sort_values("mean", ascending=False).round(0)
           .rename(columns={"mean": "Avg runtime (min)", "size": "Movies"}).reset_index()
           .rename(columns={"genre": "Genre"}))
season_mix = (df[df["type"] == "TV Show"]["seasons"].value_counts(normalize=True).mul(100).round(1)
              .sort_index().rename_axis("Seasons").reset_index(name="Share of TV shows %"))
lag = (df["year_added"] - df["release_year"]).dropna()

per_year.to_csv(OUT / "titles_per_year.csv", index=False)
top_countries.to_csv(OUT / "top_countries.csv", index=False)
top_genres.to_csv(OUT / "top_genres.csv", index=False)
runtime.to_csv(OUT / "runtime_by_genre.csv", index=False)

total = len(df)
movie_share = (df["type"] == "Movie").mean() * 100
peak = per_year.loc[per_year["Titles"].idxmax()]
first, last_y = per_year.iloc[0], per_year.iloc[-1]
longest, shortest = runtime.iloc[0], runtime.iloc[-1]
low_tv = per_year.loc[per_year["TV share %"].idxmin()]

# ---------------------------------------------------------------- 3. CHARTS (PNG)
line_png(per_year["Year"], per_year["Titles"], f"Titles added per year peaked in {int(peak['Year'])}",
         CHARTS / "titles_per_year.png", "Titles added")
line_png(per_year["Year"], per_year["TV share %"], f"TV share of new titles: low of {low_tv['TV share %']:.0f}% in {int(low_tv['Year'])}, {last_y['TV share %']:.0f}% in {int(last_y['Year'])}",
         CHARTS / "tv_share_by_year.png", "TV share (%)")
bar_png(top_countries["Country"], top_countries["Titles"], f"{top_countries.iloc[0]['Country']} leads the catalogue",
        CHARTS / "top_countries.png", highlight=top_countries.iloc[0]["Country"], horizontal=True)
bar_png(runtime["Genre"], runtime["Avg runtime (min)"],
        f"{longest['Genre']} movies run longest ({longest['Avg runtime (min)']:.0f} min)",
        CHARTS / "runtime_by_genre.png", highlight=longest["Genre"], horizontal=True)

# ---------------------------------------------------------------- 4. EXCEL DASHBOARD
data_cols = ["show_id", "type", "title", "country", "year_added", "release_year", "rating", "listed_in"]
build_dashboard(
    OUT / "dashboard.xlsx",
    "Streaming Catalogue Trends",
    "Netflix Movies and TV Shows data (Kaggle), titles added to 2021. Total titles is a live formula on the Data sheet.",
    kpis=[("Total titles", total, "#,##0", f"=COUNTA(Data!A2:A{total + 1})"),
          ("Movies", float(movie_share), '0.0"%"'),
          ("Countries", int(countries["c"].nunique()), "0")],
    tables={"year": per_year, "countries": top_countries, "genres": top_genres, "runtime": runtime},
    charts=[
        {"table": "year", "kind": "line", "cat": "Year", "val": "Titles",
         "title": f"Titles added per year (peak {int(peak['Year'])})"},
        {"table": "year", "kind": "line", "cat": "Year", "val": "TV share %", "title": "TV share of new titles (%)"},
        {"table": "countries", "kind": "bar", "cat": "Country", "val": "Titles", "title": "Top 10 countries"},
        {"table": "runtime", "kind": "bar", "cat": "Genre", "val": "Avg runtime (min)",
         "title": "Average movie runtime by genre"},
    ],
    data=df[data_cols], data_formats=None,
)

# ---------------------------------------------------------------- 5. FINDINGS
findings = f"""# Findings (generated from the data)

- {total:,} titles; {movie_share:.0f}% movies, {100 - movie_share:.0f}% TV shows.
- Titles added per year went from {int(first['Titles']):,} in {int(first['Year'])} to a peak of {int(peak['Titles']):,} in {int(peak['Year'])}
  ({int(last_y['Titles']):,} in {int(last_y['Year'])}, a partial year).
- The TV share of new titles was {first['TV share %']}% in {int(first['Year'])}, fell to a low of {low_tv['TV share %']}% in {int(low_tv['Year'])}
  and was {last_y['TV share %']}% in {int(last_y['Year'])}.
- Top countries: {', '.join(f"{r.Country} ({r.Titles:,})" for r in top_countries.head(3).itertuples())}.
- Top genres: {', '.join(f"{r.Genre} ({r.Titles:,})" for r in top_genres.head(3).itertuples())}.
- Longest movies: {longest['Genre']} ({longest['Avg runtime (min)']:.0f} min); shortest: {shortest['Genre']} ({shortest['Avg runtime (min)']:.0f} min).
- Most TV shows ({season_mix.iloc[0]['Share of TV shows %']}%) have only {int(season_mix.iloc[0]['Seasons'])} season.
- Typical gap between release and being added: median {lag.median():.0f} year(s); {(lag <= 1).mean() * 100:.0f}% of titles were added within a year of release.

## Cleaning log
""" + "\n".join(f"- {line}" for line in log)
(OUT / "findings.md").write_text(findings, encoding="utf-8")
print(findings)
