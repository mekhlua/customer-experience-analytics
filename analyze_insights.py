"""Compare the banks and draw the charts. Every number is calculated from the reviews."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from thematic_analysis import THEMES

REVIEWS = "data/reviews_with_sentiment.csv"
THEME_TABLE = "results/themes.csv"
BANKS = ["CBE", "BOA", "Dashen"]
BLUE, GREY, INK, MUTED = "#257de0", "#d5d8dc", "#191919", "#666666"


def compare_ratings(df):
    """Compare banks over the same dates. CBE gets reviews faster, so its 1,000 are newer."""
    start = df.groupby("bank")["date"].min().max()
    same = df[df["date"] >= start]
    table = same.groupby("bank")["rating"].agg(
        reviews="size", average="mean", low_star_percent=lambda r: 100 * (r <= 2).mean()
    ).round({"average": 2, "low_star_percent": 1})
    return start, same["date"].max(), table.reindex(BANKS)


def top_themes(themes, n=3):
    named = themes[themes["theme"].isin(THEMES)].sort_values("reviews", ascending=False)
    return {bank: named[named["bank"] == bank].head(n)[["theme", "reviews", "percent"]]
            .to_dict("records") for bank in BANKS}


def style(ax):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=INK)
    ax.set_xticks([])


def draw_themes(themes, path):
    order = (themes[themes["theme"].isin(THEMES)].groupby("theme")["percent"].mean()
             .sort_values().index)
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6), sharey=True, sharex=True)
    for ax, bank in zip(axes, BANKS):
        data = themes[themes["bank"] == bank].set_index("theme")
        values = data.loc[order, "percent"]
        top = values.nlargest(3).index
        ax.barh(order, values, color=[BLUE if t in top else GREY for t in order], height=0.65)
        for y, value in enumerate(values):
            ax.text(value + 0.4, y, f"{value:.0f}%", va="center", color=INK, fontsize=9)
        ax.set_title(f"{bank}\n{data['low_star_reviews'].iloc[0]} low-star reviews",
                     loc="left", fontsize=11, color=INK)
        style(ax)
    fig.suptitle("What 1 and 2 star reviews mention (each bank's top 3 in blue)",
                 x=0.01, ha="left", fontsize=13, weight="bold", color=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def draw_ratings(table, start, end, path):
    fig, ax = plt.subplots(figsize=(7, 2.6))
    data = table.sort_values("low_star_percent")
    names = [f"{b} ({int(r.reviews)} reviews)" for b, r in data.iterrows()]
    ax.barh(names, data["low_star_percent"], color=BLUE, height=0.55)
    for y, value in enumerate(data["low_star_percent"]):
        ax.text(value + 0.4, y, f"{value:.0f}%", va="center", color=INK)
    ax.set_title("Share of reviews with 1 or 2 stars", loc="left", weight="bold", color=INK)
    style(ax)
    fig.text(0.01, 0.02, f"Same period for all banks: {start} to {end}", color=MUTED, fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def main():
    df = pd.read_csv(REVIEWS, keep_default_na=False)
    themes = pd.read_csv(THEME_TABLE)
    start, end, table = compare_ratings(df)
    draw_themes(themes, "results/themes.png")
    draw_ratings(table, start, end, "results/low_star_share.png")
    summary = {"same_period": [start, end], "ratings": table.to_dict("index"),
               "top_themes": top_themes(themes)}
    with open("results/summary.json", "w") as file:
        json.dump(summary, file, indent=2)
    print(table.to_string())
    print(json.dumps(summary["top_themes"], indent=1))


if __name__ == "__main__":
    main()
