"""Load the reviews into Oracle. Running it again replaces the old rows.

Create the tables once with schema.sql, then set ORACLE_USER, ORACLE_PASSWORD and ORACLE_DSN.
"""
import os

import pandas as pd

IN = "data/reviews_with_sentiment.csv"
INSERT = """
    INSERT INTO reviews (bank_id, review, rating, review_date, source,
                         sentiment_label, sentiment_score)
    VALUES (:1, :2, :3, TO_DATE(:4, 'YYYY-MM-DD'), :5, :6, :7)
"""


def load(connection, df):
    cursor = connection.cursor()
    cursor.execute("DELETE FROM reviews")
    cursor.execute("DELETE FROM banks")
    cursor.executemany("INSERT INTO banks (name) VALUES (:1)", [[b] for b in df["bank"].unique()])
    cursor.execute("SELECT name, id FROM banks")
    bank_ids = dict(cursor.fetchall())
    rows = [
        (bank_ids[r.bank], r.review, int(r.rating), r.date, r.source, r.sentiment_label,
         None if r.sentiment_label == "not scored" else float(r.sentiment_score))
        for r in df.itertuples()
    ]
    cursor.executemany(INSERT, rows)
    connection.commit()  # nothing is saved, or deleted, unless every row worked
    return len(rows)


def main():
    import oracledb

    missing = [n for n in ("ORACLE_USER", "ORACLE_PASSWORD", "ORACLE_DSN") if not os.getenv(n)]
    if missing:
        raise SystemExit(f"Set these environment variables first: {', '.join(missing)}")
    df = pd.read_csv(IN, keep_default_na=False)
    with oracledb.connect(user=os.environ["ORACLE_USER"], password=os.environ["ORACLE_PASSWORD"],
                          dsn=os.environ["ORACLE_DSN"]) as connection:
        print(f"Saved {load(connection, df)} reviews to Oracle.")


if __name__ == "__main__":
    main()
