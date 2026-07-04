"""
keyword_extractor.py
---------------------
Extracts the most common meaningful words/phrases per brand from its
headlines — this is what turns "sentiment is 73%" into "customers are
talking about battery life and pricing."

We use CountVectorizer (simple word-frequency counting with stopwords
removed) instead of a heavy transformer-based keyword model. Why?
Headlines are short and this is genuinely a well-solved problem with
a simple tool — no need for a 500MB model to count words.

IMPORTANT: we exclude the brand's OWN name from its keyword list.
Without this, "Swiss Beauty" headlines just surface "swiss", "beauty",
"swiss beauty" as top keywords — technically correct but useless, since
of course a brand's articles mention its own name a lot. Removing it
surfaces the ACTUAL topics (e.g. "PE round", "UAE market", "revenue").
"""

import re
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer


def _brand_stopwords(brand_name: str) -> set:
    """
    Build the set of words to exclude for a given brand: every individual
    word in its name, lowercased (e.g. "Swiss Beauty" -> {"swiss", "beauty"}).
    """
    words = re.findall(r"[a-zA-Z]+", brand_name.lower())
    return set(words)


def extract_keywords_for_brand(headlines: list[str], brand_name: str = "", top_n: int = 8) -> list[tuple[str, int]]:
    """
    Given a list of headlines for ONE brand, return the top_n most
    frequent meaningful words/phrases (1-2 word phrases), EXCLUDING
    the brand's own name, as [(word, count), ...].
    """
    if not headlines:
        return []

    brand_words = _brand_stopwords(brand_name)

    try:
        vectorizer = CountVectorizer(
            stop_words="english",
            ngram_range=(1, 2),   # capture single words AND 2-word phrases like "battery life"
            max_features=300,
        )
        matrix = vectorizer.fit_transform(headlines)
        counts = matrix.sum(axis=0).A1
        vocab = vectorizer.get_feature_names_out()

        word_counts = []
        for word, count in zip(vocab, counts):
            # Skip this keyword if EVERY token in it is part of the brand's own name
            # e.g. skip "swiss", "beauty", "swiss beauty" for brand "Swiss Beauty"
            tokens = word.split()
            if brand_words and all(tok in brand_words for tok in tokens):
                continue
            word_counts.append((word, count))

        word_counts.sort(key=lambda x: x[1], reverse=True)
        return word_counts[:top_n]
    except ValueError:
        # happens if headlines are all stopwords/brand-name after cleaning
        return []


def extract_keywords_by_brand(scored_df: pd.DataFrame, top_n: int = 8) -> dict:
    """
    Given the full scored DataFrame (brand, headline, ...), return a dict:
        { brand_name: [(keyword, count), ...], ... }
    """
    result = {}
    for brand in scored_df["brand"].unique():
        headlines = scored_df.loc[scored_df["brand"] == brand, "headline"].tolist()
        result[brand] = extract_keywords_for_brand(headlines, brand_name=brand, top_n=top_n)
    return result


if __name__ == "__main__":
    sample = [
        "Swiss Beauty explores maiden PE round",
        "Swiss Beauty enters UAE market with Modist Global",
        "Why Swiss Beauty is ditching traditional ads to chase Rs 750 cr revenue",
    ]
    print(extract_keywords_for_brand(sample, brand_name="Swiss Beauty"))
