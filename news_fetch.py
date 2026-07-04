"""
news_fetch.py
--------------
Fetches recent news headlines for a brand (or competitor) using Google
News RSS — no API key needed, and it's free.

WHY RSS instead of scraping a webpage directly?
RSS feeds are designed to be machine-readable (that's their whole
purpose), so they're far more stable than trying to scrape HTML off a
news website, which breaks the moment the site redesigns its layout.
"""

import feedparser
import pandas as pd
from urllib.parse import quote


def fetch_headlines(brand_name: str, country: str = "IN", max_results: int = 20, context: str = ""):
    """
    Fetch recent news headlines mentioning `brand_name`.

    Parameters
    ----------
    context : str, optional
        An industry/category keyword (e.g. "smartwatch") appended to the
        search. This solves the "brand name is also an ordinary word"
        problem -- e.g. searching bare "Noise" returns articles about
        actual noise (traffic noise, signal noise, complaints), because
        that word is common English. Adding context narrows the search
        to "Noise" smartwatch, which reliably finds the BRAND instead.

    Returns
    -------
    df : pd.DataFrame  columns: brand, headline, source, published, link
         (capped at max_results rows — used for sentiment/keyword analysis)
    total_available : int
         TOTAL number of articles Google News found for this brand,
         BEFORE capping. Used for a genuine share-of-voice comparison,
         separate from how many headlines we bothered to analyze in detail.
    """
    # Wrap in quotes BEFORE encoding -- this tells Google News "match this
    # exact phrase," not "find articles loosely related to these words."
    search_phrase = f'"{brand_name}"'
    if context:
        search_phrase += f" {context}"

    query = quote(search_phrase)
    url = f"https://news.google.com/rss/search?q={query}&hl=en-{country}&gl={country}&ceid={country}:en"

    feed = feedparser.parse(url)
    total_available = len(feed.entries)

    rows = []
    for entry in feed.entries:  # check ALL entries, not just the first max_results
        if len(rows) >= max_results:
            break

        headline = entry.get("title", "")
        headline_lower = headline.lower()

        # Safety net #1: drop anything that doesn't actually contain the brand name.
        if brand_name.lower() not in headline_lower:
            continue

        # Safety net #2: Google News' RSS search does NOT reliably enforce
        # "both terms must appear" -- it treats an extra context word as a
        # soft relevance hint, not a hard requirement. So we can't trust
        # Google to actually filter by context; we verify it ourselves.
        # This means if context="smartwatch" is given, we ONLY keep
        # headlines that literally contain "smartwatch" too -- guaranteeing
        # correctness regardless of how Google's backend interprets the query.
        #
        # Trade-off: this is strict -- a genuine brand article that doesn't
        # happen to use the exact context word gets excluded too. We accept
        # lower recall (fewer results) in exchange for correctness (no
        # unrelated "noise pollution" articles sneaking in).
        if context and context.lower() not in headline_lower:
            continue

        rows.append({
            "brand": brand_name,
            "headline": headline,
            "source": entry.get("source", {}).get("title", "Unknown") if hasattr(entry, "source") else "Unknown",
            "published": entry.get("published", ""),
            "link": entry.get("link", ""),
        })

    return pd.DataFrame(rows), total_available


def fetch_all(brand_name: str, competitors: list[str], country: str = "IN", max_results: int = 20, context: str = ""):
    """
    Fetch headlines for the main brand AND all its competitors.

    Returns
    -------
    combined_df : pd.DataFrame   all headlines, capped per brand at max_results
    mentions : dict              { brand_name: total_available_articles_found }
    """
    all_names = [brand_name] + list(competitors)
    dfs = []
    mentions = {}

    for name in all_names:
        df, total = fetch_headlines(name, country, max_results, context=context)
        dfs.append(df)
        mentions[name] = total

    combined = pd.concat(dfs, ignore_index=True)
    return combined, mentions


if __name__ == "__main__":
    # Compare: bare "Noise" (ambiguous) vs "Noise" + context (disambiguated)
    df_bare, total_bare = fetch_headlines("Noise")
    print("--- Without context ---")
    print(df_bare["headline"].head())

    df_ctx, total_ctx = fetch_headlines("Noise", context="smartwatch")
    print("\n--- With context='smartwatch' ---")
    print(df_ctx["headline"].head())
