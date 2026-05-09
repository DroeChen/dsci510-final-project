# DSCI 510 Final Project
## Determinants of Cinematic Success: A Multi-Source Analysis of Ratings and Box Office Performance

**Author:** Zhuohao Chen

---

## 1. Project Overview

This project investigates what factors are associated with *movie success*, where success is operationalized along two complementary dimensions:

1. **Audience reception**, measured by IMDb rating and TMDb vote averages.
2. **Commercial performance**, measured by reported box office revenue.

The project combines three independent data sources into a single analysis table and uses it to study the relationships between budget, popularity, voting activity, release year, ratings, and revenue. The central questions are:

- Are highly rated movies also more profitable?
- How have ratings and revenue changed across release years?
- Which variables (budget, popularity, vote activity) most strongly relate to revenue?

---

## 2. Data Sources

Three sources are used, each contributing different signals about the same underlying universe of movies.

| # | Source | What it provides | Access method |
|---|--------|------------------|---------------|
| 1 | **TMDb API** | `title`, `release_date`, `popularity`, `vote_average`, `vote_count`, `original_language` | Live REST API (`/movie/popular`) |
| 2 | **IMDb non-commercial datasets** | `rating` (averageRating), `num_votes` (numVotes), `primaryTitle`, `startYear` | Public `.tsv.gz` downloads |
| 3 | **The Movies Dataset (Kaggle)** | `imdb_id`, `title`, `release_date`, `budget`, `revenue`, `popularity`, `vote_average`, `vote_count` | Local CSV (`movies_metadata.csv`) |

Links:
- TMDb API: https://developer.themoviedb.org/docs/getting-started
- IMDb non-commercial datasets: https://developer.imdb.com/non-commercial-datasets/
- The Movies Dataset on Kaggle: https://www.kaggle.com/datasets/rounakbanik/the-movies-dataset

> **Note on the proposal change.** The original proposal listed Box Office Mojo as the third source. It was replaced with the Kaggle Movies Dataset because Kaggle provides a stable static snapshot that integrates cleanly with both TMDb (via title and year) and IMDb (via `imdb_id`), avoiding the brittleness of scraping Box Office Mojo.

---

## 3. Project Structure

```text
Final/
├── README.md                       # this file
├── requirements.txt                # Python dependencies
├── proposal.pdf                    # original project proposal
├── data/
│   ├── raw/                        # original downloads (not committed if large)
│   │   ├── movies_metadata.csv
│   │   ├── imdb_title_basics.tsv.gz
│   │   ├── imdb_title_ratings.tsv.gz
│   │   └── tmdb_movies_raw.csv
│   └── processed/                  # cleaned + integrated outputs
│       ├── kaggle_movies_cleaned.csv
│       ├── imdb_movies_cleaned.csv
│       ├── tmdb_movies_cleaned.csv
│       └── integrated_movies.csv   # final analysis table
├── results/
│   ├── rating_vs_revenue.png
│   ├── popularity_vs_revenue.png
│   ├── average_rating_by_year.png
│   ├── average_revenue_by_year.png
│   ├── summary_statistics.csv
│   └── Final report.pdf
└── src/
    ├── get_data.py                 # step 1: data collection
    ├── clean_data.py               # step 2: cleaning each source
    ├── integrate_data.py           # step 3: join into one table
    └── analyze_visualize.py        # step 4: plots + summary stats
```

---

## 4. Setup

### Requirements

- Python 3.9+
- Internet access (only for IMDb downloads and TMDb API calls)
- A free TMDb API key (set as the `TMDB_API_KEY` environment variable)
- The Kaggle file `movies_metadata.csv` placed in `data/raw/` (download from the Kaggle page above)

### Install

```bash
git clone <this-repo>
cd Final
python -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### TMDb API key

```bash
export TMDB_API_KEY="your_api_key_here"   # on Windows (PowerShell): $env:TMDB_API_KEY="..."
```

If the key is not set, `get_data.py` skips the TMDb step and the rest of the pipeline still runs (TMDb fields will be missing in the integrated table).

---

## 5. Running the Pipeline

The four scripts are designed to run **in order**, each reading the output of the previous step. From the project root:

```bash
# Step 1: collect raw data
python src/get_data.py

# Step 2: clean each source independently
python src/clean_data.py

# Step 3: integrate into one analysis table
python src/integrate_data.py

# Step 4: generate plots and summary statistics
python src/analyze_visualize.py
```

End-to-end, the pipeline produces:

- `data/processed/integrated_movies.csv` — the unified analysis table
- `results/*.png` — the four figures
- `results/summary_statistics.csv` — descriptive statistics

---

## 6. Pipeline Details

### Step 1 — `get_data.py`
- Verifies that `data/raw/movies_metadata.csv` exists (Kaggle is loaded locally).
- Downloads `title.basics.tsv.gz` and `title.ratings.tsv.gz` from IMDb if not already present.
- Calls TMDb's `/movie/popular` endpoint across 5 pages (~100 movies) and writes `tmdb_movies_raw.csv`.

### Step 2 — `clean_data.py`
For each source the cleaner:
- Keeps only the core fields needed for analysis.
- Parses `release_date` to a real date and extracts `release_year`.
- Coerces numeric columns (`budget`, `revenue`, `popularity`, `vote_count`, etc.) with `errors="coerce"`.
- Builds a `normalized_title` (lower-cased, punctuation stripped, whitespace collapsed) used as a join key.
- Drops duplicates and rows missing essential fields.

For IMDb specifically, `title.basics` is filtered to `titleType == "movie"` and joined to `title.ratings` on `tconst`, then renamed to `imdb_id`, `rating`, `num_votes`.

### Step 3 — `integrate_data.py`
Two-stage merge:

1. **Kaggle ⟕ IMDb** on the strong key `imdb_id` (left join). This brings IMDb's `rating` and `num_votes` onto the Kaggle base table.
2. **(Kaggle+IMDb) ⟕ TMDb** on `(normalized_title, release_year)` (left join). This brings in TMDb's `tmdb_id` and `original_language`.

Final columns kept: `id, imdb_id, tmdb_id, title, normalized_title, release_date, release_year, budget, revenue, rating, num_votes, popularity, vote_average, vote_count, original_language`.

### Step 4 — `analyze_visualize.py`
Produces:
- `rating_vs_revenue.png` — scatter, IMDb rating vs revenue (revenue > 0 only).
- `popularity_vs_revenue.png` — scatter, TMDb popularity vs revenue.
- `average_rating_by_year.png` — yearly mean of IMDb rating.
- `average_revenue_by_year.png` — yearly mean of revenue (revenue > 0 only).
- `summary_statistics.csv` — `describe()` over all numeric columns.

---

## 7. Final Dataset Snapshot

| Property | Value |
|----------|-------|
| Rows in `integrated_movies.csv` | 45,291 |
| Columns | 15 |
| Release-year span | 1874 – 2020 |
| Movies with `rating` from IMDb | 38,988 |
| Movies with `revenue > 0` | 7,397 |

Caveats: roughly 84% of rows have `revenue == 0`, which generally means revenue is unreported rather than literally zero. All revenue-based analyses therefore restrict to `revenue > 0`. TMDb-only fields (`tmdb_id`, `original_language`) are present only for the ~100 movies returned by the `/popular` endpoint that also matched the Kaggle table on title and year.

---

## 8. Headline Findings

(Full discussion in `results/final_report.pdf`.)

- **Higher ratings ≠ higher revenue.** Pearson correlation between IMDb rating and revenue is only ~0.16 on movies with `revenue > 0`. Critical reception explains very little of commercial outcomes.
- **Budget and audience engagement dominate revenue.** Strongest correlations with revenue are `vote_count` (~0.78), `budget` (~0.74), `num_votes` (~0.63), and `popularity` (~0.46).
- **Average rating has drifted slowly downward** from the 1920s–1940s peak (~6.7–7.0) to roughly 6.0–6.2 in the 2010s, likely reflecting a much larger and more diverse pool of films being rated rather than a real decline in quality.
- **Average revenue has risen sharply** since the 1990s, consistent with the rise of blockbuster-driven theatrical economics.

---

## 9. Reproducibility Notes

- `requirements.txt` pins the libraries used (`pandas`, `requests`, `matplotlib`).
- All randomness-free transformations: every script is deterministic given the same inputs.
- The IMDb dump is updated daily by IMDb; rerunning `get_data.py` may produce slightly different counts.
- The TMDb `/popular` endpoint is dynamic — the exact ~100 movies returned depend on when the script runs.

---

## 10. License & Attribution

- TMDb data is used under the TMDb API terms of service.
- IMDb data is used under IMDb's non-commercial use license.
- The Kaggle Movies Dataset is used under its dataset license.
- This project is for academic coursework (DSCI 510).
