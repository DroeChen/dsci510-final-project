from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROCESSED_FILE = Path("data/processed/integrated_movies.csv")
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    df = pd.read_csv(PROCESSED_FILE, low_memory=False)
    return df


def prepare_data(df):
    numeric_cols = [
        "rating",
        "revenue",
        "popularity",
        "vote_average",
        "vote_count",
        "budget",
        "num_votes",
        "release_year",
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def plot_rating_vs_revenue(df):
    plot_df = df.dropna(subset=["rating", "revenue"]).copy()
    plot_df = plot_df[plot_df["revenue"] > 0]

    plt.figure(figsize=(8, 6))
    plt.scatter(plot_df["rating"], plot_df["revenue"], alpha=0.4)
    plt.xlabel("IMDb Rating")
    plt.ylabel("Revenue")
    plt.title("Rating vs Revenue")
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "rating_vs_revenue.png")
    plt.close()

    print("Saved figure: results/rating_vs_revenue.png")


def plot_popularity_vs_revenue(df):
    plot_df = df.dropna(subset=["popularity", "revenue"]).copy()
    plot_df = plot_df[plot_df["revenue"] > 0]

    plt.figure(figsize=(8, 6))
    plt.scatter(plot_df["popularity"], plot_df["revenue"], alpha=0.4)
    plt.xlabel("TMDb Popularity")
    plt.ylabel("Revenue")
    plt.title("Popularity vs Revenue")
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "popularity_vs_revenue.png")
    plt.close()

    print("Saved figure: results/popularity_vs_revenue.png")


def plot_average_rating_by_year(df):
    plot_df = df.dropna(subset=["release_year", "rating"]).copy()
    yearly = plot_df.groupby("release_year", as_index=False)["rating"].mean()

    plt.figure(figsize=(10, 6))
    plt.plot(yearly["release_year"], yearly["rating"])
    plt.xlabel("Release Year")
    plt.ylabel("Average Rating")
    plt.title("Average Rating by Year")
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "average_rating_by_year.png")
    plt.close()

    print("Saved figure: results/average_rating_by_year.png")


def plot_average_revenue_by_year(df):
    plot_df = df.dropna(subset=["release_year", "revenue"]).copy()
    plot_df = plot_df[plot_df["revenue"] > 0]
    yearly = plot_df.groupby("release_year", as_index=False)["revenue"].mean()

    plt.figure(figsize=(10, 6))
    plt.plot(yearly["release_year"], yearly["revenue"])
    plt.xlabel("Release Year")
    plt.ylabel("Average Revenue")
    plt.title("Average Revenue by Year")
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "average_revenue_by_year.png")
    plt.close()

    print("Saved figure: results/average_revenue_by_year.png")


def save_summary_stats(df):
    summary = df[["rating", "revenue", "popularity", "vote_average", "vote_count", "budget", "num_votes"]].describe()
    summary.to_csv(RESULTS_DIR / "summary_statistics.csv")
    print("Saved file: results/summary_statistics.csv")


def main():
    df = load_data()
    df = prepare_data(df)

    plot_rating_vs_revenue(df)
    plot_popularity_vs_revenue(df)
    plot_average_rating_by_year(df)
    plot_average_revenue_by_year(df)
    save_summary_stats(df)

    print("Analysis and visualization step is complete.")


if __name__ == "__main__":
    main()