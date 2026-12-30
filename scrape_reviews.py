"""Download the newest Google Play reviews for three Ethiopian banking apps."""
import unicodedata
from pathlib import Path

import pandas as pd

APPS = {
    "CBE": "com.combanketh.mobilebanking",
    "BOA": "com.boa.boaMobileBanking",
    "Dashen": "com.dashen.dashensuperapp",
}
REVIEWS_PER_BANK = 1000
OUT = Path("data/reviews_clean.csv")


def scrape_reviews(app_id, count=REVIEWS_PER_BANK):
    from google_play_scraper import Sort, reviews

    # NEWEST, not MOST_RELEVANT: Google picks the "relevant" ones, which skews the sample.
    result, _ = reviews(app_id, lang="en", country="et", sort=Sort.NEWEST, count=count)
    return result


def clean_reviews(raw):
    """Keep only the useful columns. Usernames are used to find duplicates, then dropped."""
    df = raw.dropna(subset=["content", "score", "at"]).copy()
    # NFKC turns decorative letters (bold "𝗯𝗮𝗱") into normal ones ("bad").
    df["review"] = df["content"].map(
        lambda t: " ".join(unicodedata.normalize("NFKC", str(t)).split())
    )
    df = df[df["review"] != ""]
    df = df.drop_duplicates(subset=["bank", "userName", "review"])
    df["date"] = pd.to_datetime(df["at"]).dt.strftime("%Y-%m-%d")
    df = df.rename(columns={"score": "rating"})
    df["source"] = "Google Play"
    return df[["review", "rating", "date", "bank", "source"]].reset_index(drop=True)


def main():
    rows = []
    for bank, app_id in APPS.items():
        found = scrape_reviews(app_id)
        if not found:
            raise SystemExit(f"No reviews came back for {bank}. Check the app id: {app_id}")
        rows += [{**review, "bank": bank} for review in found]
    df = clean_reviews(pd.DataFrame(rows))
    OUT.parent.mkdir(exist_ok=True)
    df.to_csv(OUT, index=False)
    print(df.groupby("bank")["date"].agg(["count", "min", "max"]))
    print(f"Saved {len(df)} reviews to {OUT}")


if __name__ == "__main__":
    main()
