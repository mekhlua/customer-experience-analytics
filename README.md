# Ethiopian Banking App Reviews

[![tests](https://github.com/mekhlua/customer-experience-analytics/actions/workflows/tests.yml/badge.svg)](https://github.com/mekhlua/customer-experience-analytics/actions/workflows/tests.yml)

What do customers complain about in the mobile apps of Commercial Bank of Ethiopia (CBE),
Bank of Abyssinia (BOA) and Dashen Bank? This project collects 2,999 recent Google Play
reviews and counts the problems behind the 1 and 2 star ratings.

![Complaint themes for each bank](results/themes.png)

## Findings

| Bank | What stands out in low-star reviews | What I would do first |
|---|---|---|
| **CBE** | "Sync failed" errors: 18 low-star reviews mention sync, against 1 for the other two banks together. Several say it started after an update. | Fix syncing, and show the last known balance when it fails |
| **BOA** | The app does not work or open (18%) or crashes (15%). Several mention logging in or viewing the balance. | Reproduce the login and balance crashes on different phones |
| **Dashen** | Slow loading (15%, against 3% for CBE), and transfers that fail or arrive late (16% mention transfers or payments) | Speed up the opening screen, and show a clear status for every transfer |

**Which app has the most unhappy reviewers?** From 25 August to 28 December 2026:

![Share of low ratings for each bank](results/low_star_share.png)

Dashen has the highest share, but from only 122 reviews, so its true figure could be about
8 points higher or lower. CBE's lead over both banks is clearer.

## Two problems I had to solve

**1. The sentiment tool was not good enough.** I compared VADER's labels with the star ratings.
It called only 44% of 1 and 2 star reviews negative, and 25% of them positive. It knows English
words only, so it cannot read Amharic, or Amharic typed in Latin letters. The findings above
therefore use star ratings and complaint themes. VADER's labels are kept for comparison, and
the 158 reviews with Amharic script are marked "not scored".

**2. The banks' reviews cover different periods.** The newest 1,000 reviews go back four months
for CBE, but two years for BOA. Ratings are only compared over the four months all three share.

## How it works

| Step | File | Result |
|---|---|---|
| Collect and clean | `scrape_reviews.py` | `data/reviews_clean.csv` (no usernames) |
| Label sentiment, check it against stars | `analyze_sentiment.py` | `data/reviews_with_sentiment.csv` |
| Count complaint themes | `thematic_analysis.py` | `results/themes.csv` |
| Compare banks, draw charts | `analyze_insights.py` | `results/` |
| Load into Oracle (optional) | `schema.sql`, `insert_to_oracle.py` | `banks` and `reviews` tables |

```bash
pip install -r requirements.txt
python analyze_sentiment.py
python thematic_analysis.py
python analyze_insights.py
```

The reviews are included. Running `python scrape_reviews.py` first downloads newer ones, which
will change the numbers.

**Tests:** `pip install -r requirements-dev.txt && python -m pytest`

**Oracle:** run `schema.sql` once, set `ORACLE_USER`, `ORACLE_PASSWORD` and `ORACLE_DSN`
(for example `localhost/FREEPDB1`), then run `python insert_to_oracle.py`. Tested with Oracle Database Free.

## Limits

- Themes come from word lists, and 44 to 49% of low-star reviews match none. Many only say
  something like "worst app". Problems described only in Amharic are mostly missed.
- People who write reviews are not typical of all customers.
- A theme shows what a review mentions, not what caused the problem.
