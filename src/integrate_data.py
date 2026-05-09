from pathlib import Path
import pandas as pd

PROCESSED_DIR = Path("data/processed")

KAGGLE_FILE = PROCESSED_DIR / "kaggle_movies_cleaned.csv"
IMDB_FILE = PROCESSED_DIR / "imdb_movies_cleaned.csv"
TMDB_FILE = PROCESSED_DIR / "tmdb_movies_cleaned.csv"

OUTPUT_FILE = PROCESSED_DIR / "integrated_movies.csv"


def load_data():
    kaggle = pd.read_csv(KAGGLE_FILE, low_memory=False)
    imdb = pd.read_csv(IMDB_FILE, low_memory=False)
    tmdb = pd.read_csv(TMDB_FILE, low_memory=False)
    return kaggle, imdb, tmdb


def integrate_data():
    kaggle, imdb, tmdb = load_data()

    # Step 1: merge Kaggle and IMDb by imdb_id
    merged = kaggle.merge(
        imdb[["imdb_id", "rating", "num_votes"]],
        on="imdb_id",
        how="left"
    )

    # Step 2: merge with TMDb by normalized_title + release_year
    merged = merged.merge(
        tmdb[
            [
                "normalized_title",
                "release_year",
                "tmdb_id",
                "popularity",
                "vote_average",
                "vote_count",
                "original_language",
            ]
        ],
        on=["normalized_title", "release_year"],
        how="left",
        suffixes=("", "_tmdb")
    )

    # keep a cleaner set of final columns
    final_cols = [
        "id",
        "imdb_id",
        "tmdb_id",
        "title",
        "normalized_title",
        "release_date",
        "release_year",
        "budget",
        "revenue",
        "rating",
        "num_votes",
        "popularity",
        "vote_average",
        "vote_count",
        "original_language",
    ]

    existing_cols = [col for col in final_cols if col in merged.columns]
    merged = merged[existing_cols].copy()

    # drop rows missing the most important fields
    merged = merged.dropna(subset=["title", "release_year"])

    # optional: remove duplicates again
    merged = merged.drop_duplicates(subset=["normalized_title", "release_year"])

    merged.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved integrated data to: {OUTPUT_FILE}")
    print(f"Number of rows: {len(merged)}")
    print(f"Number of columns: {len(merged.columns)}")


def main():
    integrate_data()


if __name__ == "__main__":
    main()