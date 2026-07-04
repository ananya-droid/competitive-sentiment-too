"""
sentiment.py
------------
Scores each headline as Positive / Negative / Neutral.

We use VADER (from nltk) instead of training our own model, because:
  - It's specifically built for short text like headlines/tweets
  - It's pretrained — no training data or training step needed
  - It's fast and lightweight (no big model download)

This is a good thing to say in an interview: "I used a pretrained
sentiment model rather than training my own, since headline sentiment
is a well-solved problem and reusing a proven tool is more practical
than reinventing it."
"""

import nltk
import pandas as pd
from nltk.sentiment.vader import SentimentIntensityAnalyzer

_analyzer = None


def _get_analyzer():
    global _analyzer
    if _analyzer is None:
        try:
            _analyzer = SentimentIntensityAnalyzer()
        except LookupError:
            # First run on a machine — download the small lexicon file VADER needs
            nltk.download("vader_lexicon")
            _analyzer = SentimentIntensityAnalyzer()
    return _analyzer


def score_headline(text: str) -> dict:
    """
    Returns a dict: {compound, positive, negative, neutral, label}
    - compound: single score from -1 (very negative) to +1 (very positive)
    - label: "Positive" / "Negative" / "Neutral" based on the compound score
    """
    analyzer = _get_analyzer()
    scores = analyzer.polarity_scores(text)

    compound = scores["compound"]
    if compound >= 0.05:
        label = "Positive"
    elif compound <= -0.05:
        label = "Negative"
    else:
        label = "Neutral"

    return {
        "compound": compound,
        "positive": scores["pos"],
        "negative": scores["neg"],
        "neutral": scores["neu"],
        "label": label,
    }


def add_sentiment(df: pd.DataFrame, text_col: str = "headline") -> pd.DataFrame:
    """
    Takes a DataFrame with a headline column and adds sentiment columns to it.
    """
    df = df.copy()
    scored = df[text_col].apply(score_headline)
    scored_df = pd.DataFrame(list(scored))
    return pd.concat([df.reset_index(drop=True), scored_df], axis=1)


if __name__ == "__main__":
    print(score_headline("Titan launches innovative new smartwatch, wins praise from customers"))
    print(score_headline("Titan faces backlash after product recall scandal"))
