from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

KAGGLE_RAW = RAW_DIR / "movies_metadata.csv"
IMDB_BASICS_RAW = RAW_DIR / "imdb_title_basics.tsv.gz"
IMDB_RATINGS_RAW = RAW_DIR / "imdb_title_ratings.tsv.gz"
TMDB_RAW = RAW_DIR / "tmdb_movies_raw.csv"

KAGGLE_OUT = PROCESSED_DIR / "kaggle_movies_cleaned.csv"
IMDB_OUT = PROCESSED_DIR / "imdb_movies_cleaned.csv"
TMDB_OUT = PROCESSED_DIR / "tmdb_movies_cleaned.csv"


def normalize_title(series):
    return (
        series.astype(str)
        .str.lower()
        .str.strip()
        .str.replace(r"[^\w\s]", "", regex=True)
        .str.replace(r"\s+", " ", regex=True)
    )


def clean_kaggle():
    df = pd.read_csv(KAGGLE_RAW, low_memory=False)

    keep_cols = [
        "id",
        "imdb_id",
        "title",
        "release_date",
        "budget",
        "revenue",
        "popularity",
        "vote_average",
        "vote_count",
    ]
    df = df[keep_cols].copy()

    df = df.dropna(subset=["title", "release_date"])

    df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
    df = df.dropna(subset=["release_date"])
    df["release_year"] = df["release_date"].dt.year

    numeric_cols = ["budget", "revenue", "popularity", "vote_average", "vote_count"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["normalized_title"] = normalize_title(df["title"])
    df = df.drop_duplicates(subset=["normalized_title", "release_year"])

    df.to_csv(KAGGLE_OUT, index=False)
    print(f"Saved cleaned Kaggle data to: {KAGGLE_OUT}")


def clean_imdb():
    basics = pd.read_csv(IMDB_BASICS_RAW, sep="\t", low_memory=False)
    ratings = pd.read_csv(IMDB_RATINGS_RAW, sep="\t", low_memory=False)

    basics = basics[["tconst", "titleType", "primaryTitle", "startYear"]].copy()
    ratings = ratings[["tconst", "averageRating", "numVotes"]].copy()

    basics = basics[basics["titleType"] == "movie"]
    basics = basics[basics["startYear"] != "\\N"]

    df = basics.merge(ratings, on="tconst", how="inner")

    df = df.rename(
        columns={
            "tconst": "imdb_id",
            "primaryTitle": "title",
            "startYear": "release_year",
            "averageRating": "rating",
            "numVotes": "num_votes",
        }
    )

    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["num_votes"] = pd.to_numeric(df["num_votes"], errors="coerce")

    df = df.dropna(subset=["title", "release_year"])
    df["normalized_title"] = normalize_title(df["title"])
    df = df.drop_duplicates(subset=["imdb_id"])

    df.to_csv(IMDB_OUT, index=False)
    print(f"Saved cleaned IMDb data to: {IMDB_OUT}")


def clean_tmdb():
    df = pd.read_csv(TMDB_RAW, low_memory=False)

    keep_cols = [
        "tmdb_id",
        "title",
        "release_date",
        "popularity",
        "vote_average",
        "vote_count",
        "original_language",
    ]
    df = df[keep_cols].copy()

    df = df.dropna(subset=["title", "release_date"])

    df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
    df = df.dropna(subset=["release_date"])
    df["release_year"] = df["release_date"].dt.year

    numeric_cols = ["popularity", "vote_average", "vote_count"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["normalized_title"] = normalize_title(df["title"])
    df = df.drop_duplicates(subset=["normalized_title", "release_year"])

    df.to_csv(TMDB_OUT, index=False)
    print(f"Saved cleaned TMDb data to: {TMDB_OUT}")


def main():
    clean_kaggle()
    clean_imdb()
    clean_tmdb()
    print("All cleaned files have been saved in data/processed/.")


if __name__ == "__main__":
    main()