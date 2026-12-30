"""Label each review positive, neutral or negative, and check the labels against the stars."""
import re

import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

IN = "data/reviews_clean.csv"
OUT = "data/reviews_with_sentiment.csv"
AMHARIC = re.compile(r"[\u1200-\u137f]")


def label(score):
    if score >= 0.05:
        return "positive"
    if score <= -0.05:
        return "negative"
    return "neutral"


def add_sentiment(df):
    analyzer = SentimentIntensityAnalyzer()
    df = df.copy()
    df["amharic_script"] = df["review"].map(lambda t: bool(AMHARIC.search(t)))
    df["sentiment_score"] = [analyzer.polarity_scores(t)["compound"] for t in df["review"]]
    df["sentiment_label"] = df["sentiment_score"].map(label)
    # VADER only knows English words, so a guess about Amharic text would be meaningless.
    df.loc[df["amharic_script"], "sentiment_label"] = "not scored"
    return df


def check_against_stars(df):
    """How often does the label agree with the stars? 1-2 is negative, 4-5 is positive."""
    df = df[(df["rating"] != 3) & ~df["amharic_script"]]
    stars = df["rating"].map(lambda r: "negative" if r <= 2 else "positive")
    return pd.crosstab(stars.rename("stars"), df["sentiment_label"], normalize="index").round(3)


def main():
    df = add_sentiment(pd.read_csv(IN, keep_default_na=False))
    df.to_csv(OUT, index=False)
    print(df["sentiment_label"].value_counts().to_string())
    print("\nShare of each star group given each label:")
    print(check_against_stars(df).to_string())


if __name__ == "__main__":
    main()
