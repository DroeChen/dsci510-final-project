import os
from pathlib import Path

import pandas as pd
import requests

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

KAGGLE_FILE = RAW_DIR / "movies_metadata.csv"

IMDB_BASICS_URL = "https://datasets.imdbws.com/title.basics.tsv.gz"
IMDB_RATINGS_URL = "https://datasets.imdbws.com/title.ratings.tsv.gz"

IMDB_BASICS_FILE = RAW_DIR / "imdb_title_basics.tsv.gz"
IMDB_RATINGS_FILE = RAW_DIR / "imdb_title_ratings.tsv.gz"

TMDB_OUTPUT_FILE = RAW_DIR / "tmdb_movies_raw.csv"


def check_kaggle_file():
    if KAGGLE_FILE.exists():
        print(f"Found Kaggle file: {KAGGLE_FILE}")
    else:
        print(f"Missing Kaggle file: {KAGGLE_FILE}")
        print("Please place movies_metadata.csv in data/raw/ before continuing.")


def download_file(url, output_path):
    response = requests.get(url, stream=True, timeout=60)
    response.raise_for_status()

    with open(output_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    print(f"Downloaded: {output_path}")


def get_imdb_data():
    if IMDB_BASICS_FILE.exists():
        print(f"Already downloaded: {IMDB_BASICS_FILE}")
    else:
        download_file(IMDB_BASICS_URL, IMDB_BASICS_FILE)

    if IMDB_RATINGS_FILE.exists():
        print(f"Already downloaded: {IMDB_RATINGS_FILE}")
    else:
        download_file(IMDB_RATINGS_URL, IMDB_RATINGS_FILE)


def fetch_tmdb_popular_movies(api_key, pages=5):
    all_movies = []

    for page in range(1, pages + 1):
        url = "https://api.themoviedb.org/3/movie/popular"
        params = {
            "api_key": api_key,
            "language": "en-US",
            "page": page,
        }

        response = requests.get(url, params=params, timeout=60)
        response.raise_for_status()
        data = response.json()

        results = data.get("results", [])
        for movie in results:
            all_movies.append(
                {
                    "tmdb_id": movie.get("id"),
                    "title": movie.get("title"),
                    "release_date": movie.get("release_date"),
                    "popularity": movie.get("popularity"),
                    "vote_average": movie.get("vote_average"),
                    "vote_count": movie.get("vote_count"),
                    "original_language": movie.get("original_language"),
                    "overview": movie.get("overview"),
                }
            )

    return pd.DataFrame(all_movies)


def get_tmdb_data():
    api_key = os.getenv("TMDB_API_KEY")

    if not api_key:
        print("TMDB API key not found, so the TMDb step was skipped.")
        return

    df = fetch_tmdb_popular_movies(api_key, pages=5)
    df.to_csv(TMDB_OUTPUT_FILE, index=False)
    print(f"Saved TMDb data to: {TMDB_OUTPUT_FILE}")


def main():
    print("Checking Kaggle file...")
    check_kaggle_file()

    print("\nGetting IMDb data...")
    get_imdb_data()

    print("\nGetting TMDb data...")
    get_tmdb_data()

    print("\nRaw data collection is complete.")


if __name__ == "__main__":
    main()