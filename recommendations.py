"""
recommendations.py
-------------------
Turns the numbers (sentiment scores, share of voice, keywords) into
plain-English observations and recommendations — WITHOUT using an LLM.

This is just a set of if/else rules comparing your brand's numbers to
its competitors'. It's simple on purpose: you can explain every single
line of logic in an interview, unlike an LLM-generated paragraph where
you can't fully explain *why* it said what it said.
"""

import pandas as pd


def generate_recommendations(brand_name: str, summary_df: pd.DataFrame, keywords_by_brand: dict) -> list[str]:
    """
    Returns a list of plain-English insight/recommendation sentences.
    """
    insights = []

    if summary_df.empty or brand_name not in summary_df["brand"].values:
        return ["Not enough data was collected to generate recommendations."]

    brand_row = summary_df[summary_df["brand"] == brand_name].iloc[0]
    competitors_df = summary_df[summary_df["brand"] != brand_name]

    if competitors_df.empty:
        return ["Add at least one competitor to generate comparative recommendations."]

    avg_competitor_sentiment = competitors_df["avg_sentiment"].mean()
    avg_competitor_sov = competitors_df["share_of_voice_pct"].mean()

    # --- Sentiment comparison ---
    if brand_row["avg_sentiment"] > avg_competitor_sentiment + 0.05:
        insights.append(
            f"{brand_name}'s news sentiment ({brand_row['avg_sentiment']:.2f}) is notably more "
            f"positive than the competitor average ({avg_competitor_sentiment:.2f}), suggesting "
            f"favorable current media perception worth reinforcing in marketing."
        )
    elif brand_row["avg_sentiment"] < avg_competitor_sentiment - 0.05:
        insights.append(
            f"{brand_name}'s news sentiment ({brand_row['avg_sentiment']:.2f}) trails the "
            f"competitor average ({avg_competitor_sentiment:.2f}). Reviewing recent negative "
            f"coverage topics below is recommended to identify the driver."
        )
    else:
        insights.append(
            f"{brand_name}'s news sentiment is roughly in line with competitors — no major "
            f"perception gap detected in this period."
        )

    # --- Share of voice comparison ---
    if brand_row["share_of_voice_pct"] < avg_competitor_sov - 5:
        insights.append(
            f"{brand_name} has a lower share of voice ({brand_row['share_of_voice_pct']:.1f}%) "
            f"than competitors average ({avg_competitor_sov:.1f}%), indicating less media/news "
            f"presence — consider increasing PR or launch-related news activity."
        )
    elif brand_row["share_of_voice_pct"] > avg_competitor_sov + 5:
        insights.append(
            f"{brand_name} is dominating the news conversation with {brand_row['share_of_voice_pct']:.1f}% "
            f"share of voice, well above the competitor average of {avg_competitor_sov:.1f}%."
        )

    # --- Negative sentiment flag ---
    if "Negative" in brand_row and brand_row["Negative"] > 25:
        insights.append(
            f"{brand_name} has a relatively high proportion of negative headlines "
            f"({brand_row['Negative']:.0f}%) — worth investigating the specific complaints "
            f"driving this before it affects broader brand perception."
        )

    # --- Keyword-driven insight ---
    brand_keywords = keywords_by_brand.get(brand_name, [])
    if brand_keywords:
        top_terms = ", ".join([kw for kw, _ in brand_keywords[:5]])
        insights.append(f"Recent coverage of {brand_name} centers on: {top_terms}.")

    # Find the competitor with the best sentiment, to call out directly
    best_competitor = competitors_df.sort_values("avg_sentiment", ascending=False).iloc[0]
    best_comp_keywords = keywords_by_brand.get(best_competitor["brand"], [])
    if best_comp_keywords:
        comp_terms = ", ".join([kw for kw, _ in best_comp_keywords[:5]])
        insights.append(
            f"{best_competitor['brand']} currently has the strongest sentiment among competitors "
            f"({best_competitor['avg_sentiment']:.2f}), with coverage focused on: {comp_terms}."
        )

    return insights


if __name__ == "__main__":
    fake_summary = pd.DataFrame([
        {"brand": "Titan", "avg_sentiment": 0.35, "share_of_voice_pct": 20, "Negative": 30},
        {"brand": "Noise", "avg_sentiment": 0.55, "share_of_voice_pct": 40, "Negative": 10},
        {"brand": "boAt", "avg_sentiment": 0.10, "share_of_voice_pct": 40, "Negative": 20},
    ])
    fake_keywords = {
        "Titan": [("battery", 5), ("pricing", 3)],
        "Noise": [("amoled", 6), ("ai health", 4)],
    }
    for line in generate_recommendations("Titan", fake_summary, fake_keywords):
        print("-", line)
