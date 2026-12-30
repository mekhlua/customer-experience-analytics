"""Count what unhappy customers (1-2 stars) complain about, for each bank."""
import re

import pandas as pd

IN = "data/reviews_with_sentiment.csv"
OUT = "results/themes.csv"

# A review can match several themes. Word lists came from reading low-star reviews.
THEMES = {
    "Crashes and errors": r"crash|chrash|crush|glitch|\berrors?\b|\bbugs?\b|\bstuck\b|freez|stops? (?:working|suddenly)"
                          r"|keeps? (?:stopping|closing)|force clos|invalid request|malfunction",
    "Does not work or open": r"not? work|n[o']?t work|doesn.?t (?:work|open)|can.?t open"
                             r"|not open|won.?t open|stopped working|never works?",
    "Slow or loading": r"\bslow|\blag|loading|takes? (?:too |so |very )?(?:long|much time|forever)"
                       r"|takes? .{0,12}(?:time|minutes)",
    "Updates": r"\bupdat|\bupgrad|(?:new|latest|previous|old) version",
    "Network and sync": r"\bsync|network|connection|connectivity|internet|offline|wi-?fi",
    "Transfers and payments": r"transfer|transaction|send(?:ing)? money|payment|balance|deduct",
    "Login and account access": r"log ?in|logg|password|\bpin\b|\botp\b|verif|activat|sign ?in"
                                r"|link my account",
    "Phone compatibility": r"compatib|developer (?:option|mode|setting)|android \d|root(?:ed)?\b|screen ?shot"
                           r"|(?:on|for|with) my (?:device|phone)",
    "Customer support": r"cust[eo]mer (?:service|support|care)|call cent|support team|no response",
}
PATTERNS = {name: re.compile(words, re.I) for name, words in THEMES.items()}


def find_themes(text):
    return [name for name, pattern in PATTERNS.items() if pattern.search(text)]


def count_themes(df):
    """Percentage of each bank's low-star reviews that mention each theme."""
    low = df[df["rating"] <= 2]
    rows = []
    for bank, group in low.groupby("bank"):
        found = group["review"].map(find_themes)
        for theme in THEMES:
            count = int(found.map(lambda t: theme in t).sum())
            rows.append({"bank": bank, "theme": theme, "reviews": count,
                         "low_star_reviews": len(group),
                         "percent": round(100 * count / len(group), 1)})
        none = int(found.map(len).eq(0).sum())
        rows.append({"bank": bank, "theme": "(no theme found)", "reviews": none,
                     "low_star_reviews": len(group),
                     "percent": round(100 * none / len(group), 1)})
    return pd.DataFrame(rows)


def main():
    themes = count_themes(pd.read_csv(IN, keep_default_na=False))
    themes.to_csv(OUT, index=False)
    print(themes.pivot(index="theme", columns="bank", values="percent").to_string())


if __name__ == "__main__":
    main()
