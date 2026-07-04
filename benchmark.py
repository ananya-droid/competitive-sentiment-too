"""
benchmark.py
------------
Combines news_fetch + sentiment into a brand-vs-competitor comparison.
This is the "competitive benchmarking" logic layer.
"""

import pandas as pd

from news_fetch import fetch_all
from sentiment import add_sentiment


def run_benchmark(brand_name: str, competitors: list[str], country: str = "IN", max_results: int = 20, context: str = ""):
    """
    Full pipeline: fetch headlines for brand + competitors, score sentiment.

    `context`: optional industry keyword (e.g. "smartwatch") to disambiguate
    brand names that are also ordinary words (e.g. "Noise", "Fire-Boltt").

    Returns
    -------
    scored_df : pd.DataFrame  per-headline data with sentiment columns added
    mentions : dict           { brand_name: total_articles_found } — uncapped,
               used for genuine share-of-voice, separate from the sample size
    """
    raw_df, mentions = fetch_all(brand_name, competitors, country=country, max_results=max_results, context=context)
    if raw_df.empty:
        return raw_df, mentions
    scored_df = add_sentiment(raw_df, text_col="headline")
    return scored_df, mentions


def summarize_by_brand(scored_df: pd.DataFrame, mentions: dict = None) -> pd.DataFrame:
    """
    Aggregates the per-headline sentiment into one row per brand:
    average sentiment score, % positive/negative/neutral, and share of voice.

    `mentions` (from run_benchmark) gives the REAL total article count per
    brand — not capped by the analysis sample size — which is what makes
    share of voice meaningful. Without it, every brand ends up looking
    like it has roughly equal share just because we sampled equal amounts.
    """
    if scored_df.empty:
        return pd.DataFrame()

    summary = scored_df.groupby("brand").agg(
        headline_count=("headline", "count"),
        avg_sentiment=("compound", "mean"),
    ).reset_index()

    # % of headlines in each sentiment bucket, per brand
    label_pct = (
        scored_df.groupby(["brand", "label"])
        .size()
        .unstack(fill_value=0)
    )
    label_pct = label_pct.div(label_pct.sum(axis=1), axis=0) * 100
    label_pct = label_pct.reset_index()

    summary = summary.merge(label_pct, on="brand", how="left")

    # Share of voice — based on TOTAL articles found (uncapped), not the sample size
    if mentions:
        summary["total_mentions"] = summary["brand"].map(mentions).fillna(summary["headline_count"])
        total_mentions_all = summary["total_mentions"].sum()
        summary["share_of_voice_pct"] = (
            (summary["total_mentions"] / total_mentions_all * 100) if total_mentions_all > 0 else 0
        )
    else:
        # Fallback if mentions weren't passed in — old (less accurate) behavior
        total_headlines = summary["headline_count"].sum()
        summary["share_of_voice_pct"] = (summary["headline_count"] / total_headlines) * 100

    summary = summary.sort_values("avg_sentiment", ascending=False)
    return summary


if __name__ == "__main__":
    scored, mentions = run_benchmark("Titan Watches", ["Noise", "boAt", "Fastrack"], max_results=10)
    print(scored[["brand", "headline", "label", "compound"]])
    print("\n--- Mentions found (uncapped) ---")
    print(mentions)
    print("\n--- Summary by brand ---")
    print(summarize_by_brand(scored, mentions))