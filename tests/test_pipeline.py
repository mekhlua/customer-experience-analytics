import pandas as pd
import pytest

from analyze_insights import compare_ratings, top_themes
from analyze_sentiment import add_sentiment, check_against_stars
from insert_to_oracle import load
from scrape_reviews import clean_reviews
from thematic_analysis import count_themes, find_themes


def raw(**changes):
    row = {"content": "Good app", "score": 5, "at": "2026-01-02 10:00", "userName": "a",
           "bank": "CBE"}
    return {**row, **changes}


def test_clean_reviews():
    df = clean_reviews(pd.DataFrame([
        raw(), raw(),                      # the same person posting the same text
        raw(userName="b"),                 # someone else saying the same thing is kept
        raw(content=None), raw(content="   "),
        raw(content="𝗯𝗮𝗱  app", score=1),
    ]))
    assert df["review"].tolist() == ["Good app", "Good app", "bad app"]
    assert "userName" not in df.columns
    assert df["date"].iloc[0] == "2026-01-02"


def test_amharic_is_not_scored():
    df = add_sentiment(pd.DataFrame({"review": ["great app", "terrible app", "በጣም ጥሩ"],
                                     "rating": [5, 1, 5]}))
    assert df["sentiment_label"].tolist() == ["positive", "negative", "not scored"]
    assert check_against_stars(df).loc["negative", "negative"] == 1


@pytest.mark.parametrize("text, expected", [
    ("it crush every time", ["Crashes and errors"]),
    ("sync failed again", ["Network and sync"]),
    ("too slow after the update", ["Slow or loading", "Updates"]),
    ("change your developer", []),
    ("turn off developer options", ["Phone compatibility"]),
    ("nothing new", []),
])
def test_find_themes(text, expected):
    assert find_themes(text) == expected


def test_count_themes_only_uses_low_stars():
    df = pd.DataFrame({"bank": "CBE", "rating": [1, 2, 5], "review": ["slow", "bad", "slow"]})
    table = count_themes(df).set_index("theme")
    assert table.loc["Slow or loading", ["reviews", "percent"]].tolist() == [1, 50.0]
    assert table.loc["(no theme found)", "reviews"] == 1
    assert top_themes(count_themes(df), n=1)["CBE"][0]["theme"] == "Slow or loading"


def test_banks_are_compared_over_the_same_dates():
    df = pd.DataFrame({
        "bank": ["CBE", "BOA", "BOA", "Dashen", "Dashen"], "rating": [5, 1, 5, 1, 3],
        "date": ["2026-05-01", "2025-01-01", "2026-06-01", "2026-04-01", "2026-05-02"],
    })
    start, _, table = compare_ratings(df)
    assert start == "2026-05-01"
    assert table["reviews"].tolist() == [1, 1, 1]
    assert table.loc["BOA", "average"] == 5


def test_oracle_load_saves_only_after_every_row():
    class Fake:
        log = []
        def cursor(self): return self
        def execute(self, sql): self.log.append(sql.split()[0])
        def fetchall(self): return [("CBE", 7)]
        def executemany(self, sql, rows): self.log.append(rows)
        def commit(self): self.log.append("COMMIT")

    df = pd.DataFrame({"bank": ["CBE"], "review": ["ጥሩ"], "rating": [5], "date": ["2026-01-02"],
                       "source": ["Google Play"], "sentiment_label": ["not scored"],
                       "sentiment_score": [0.0]})
    assert load(Fake(), df) == 1
    assert Fake.log[-2] == [(7, "ጥሩ", 5, "2026-01-02", "Google Play", "not scored", None)]
    assert Fake.log[-1] == "COMMIT"
