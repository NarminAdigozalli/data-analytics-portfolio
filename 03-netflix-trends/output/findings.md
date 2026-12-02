# Findings (generated from the data)

- 8,807 titles; 70% movies, 30% TV shows.
- Titles added per year went from 429 in 2016 to a peak of 2,016 in 2019
  (1,498 in 2021, a partial year).
- The TV share of new titles was 41.0% in 2016, fell to a low of 25.0% in 2018
  and was 33.7% in 2021.
- Top countries: United States (3,689), India (1,046), United Kingdom (804).
- Top genres: International Movies (2,752), Dramas (2,427), Comedies (1,674).
- Longest movies: Classic Movies (119 min); shortest: Stand-Up Comedy (67 min).
- Most TV shows (67.0%) have only 1 season.
- Typical gap between release and being added: median 1 year(s); 55% of titles were added within a year of release.

## Cleaning log
- Raw rows: 8,807
- Removed 0 duplicate rows
- Converted date_added to dates; 10 rows have no date and are left out of year trends
- Labelled 831 missing countries as 'Unknown'
- Moved 3 runtimes that were typed into the rating column back to duration
- Split duration into runtime_min (movies) and seasons (TV shows)
- Clean rows: 8,807
- Exploded genre and country lists so each value is counted individually
- Trend charts use only years with 100+ titles added (left out: [2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015])