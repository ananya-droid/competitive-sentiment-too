# 📊 Competitive Sentiment Benchmarking Tool

An AI-powered tool that pulls **live news headlines** for a brand and its
competitors, scores sentiment, extracts trending topics, calculates share
of voice, and generates plain-English recommendations — plus a
downloadable Word report. Built as a Streamlit dashboard.

## What it does

1. **Fetches real headlines** for your brand + competitors via Google News RSS (free, no API key)
2. **Scores sentiment** (Positive/Negative/Neutral) on every headline using VADER
3. **Extracts top keywords/topics** per brand (what's actually being talked about)
4. **Calculates share of voice** (who's dominating the news conversation)
5. **Generates rule-based recommendations** comparing your brand to competitors
6. **Exports a Word report** you can hand to someone

## Project structure

```
competitive_sentiment/
├── data/
├── reports/                    # generated Word reports land here
├── src/
│   ├── __init__.py
│   ├── news_fetch.py           # pulls headlines from Google News RSS
│   ├── sentiment.py            # VADER sentiment scoring
│   ├── keyword_extractor.py    # top topics per brand
│   ├── benchmark.py            # combines everything + share of voice
│   ├── recommendations.py      # rule-based insight generator
│   ├── report.py               # Word report generator
│   └── app.py                  # Streamlit dashboard
└── requirements.txt
```

## How to run it

### 1. Install dependencies
```bash
cd competitive_sentiment
py -m pip install -r requirements.txt
```

### 2. First-time NLTK setup
The first time you run it, `sentiment.py` will automatically download a
small lexicon file it needs (`vader_lexicon`). This needs an internet
connection once; after that it's cached locally.

### 3. Launch the dashboard
```bash
py -m streamlit run src/app.py
```

This opens a browser tab. Enter your brand name (e.g. "Titan Watches"),
your competitors (comma-separated), pick a country, and click
**Run Benchmark**. You'll see:
- A sentiment summary table
- Sentiment + share-of-voice charts
- Top topics per brand
- Plain-English recommendations
- A "Generate Word Report" button to download everything as a `.docx`

## How each module works (quick reference)

| File | What it does | Key idea |
|---|---|---|
| `news_fetch.py` | Pulls headlines via Google News RSS | RSS is stable, unlike scraping raw HTML |
| `sentiment.py` | Scores each headline Positive/Negative/Neutral | Uses VADER — pretrained, built for short text |
| `keyword_extractor.py` | Finds top words/phrases per brand | Simple word-frequency counting (CountVectorizer), not a heavy transformer |
| `benchmark.py` | Combines fetch + sentiment, computes share of voice | Share of voice = brand's headline count ÷ total headlines |
| `recommendations.py` | Turns numbers into plain-English insights | Rule-based (if/else) — fully explainable, no black-box LLM |
| `report.py` | Builds the downloadable Word report | Uses `python-docx` |
| `app.py` | The Streamlit dashboard | Only handles UI — no ML logic lives here |

## Common issues

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` when running a file inside `src/` directly | Run via Streamlit (`py -m streamlit run src/app.py`) — don't run individual files with relative imports directly |
| `'streamlit' is not recognized` | Use `py -m streamlit run src/app.py` instead of the bare `streamlit` command |
| "No headlines found" | Try a more specific/well-known brand name, or check your internet connection — Google News RSS needs a live connection |
| NLTK download error on first run | Make sure you have an internet connection the first time you run `sentiment.py`; it needs to download `vader_lexicon` once |

## What to say about it in an interview

"I built a competitive intelligence tool that pulls live news about a
brand and its competitors, scores sentiment using VADER, extracts
trending topics with word-frequency analysis, calculates share of
voice, and generates rule-based recommendations comparing the brand
against competitors — all surfaced through a Streamlit dashboard with
one-click Word report export. I deliberately used simple, explainable
methods (VADER, CountVectorizer, rule-based logic) over heavier
transformer models, since they solved the problem well and I can fully
explain every part of the pipeline."

## Possible next steps (not built yet, good talking points)

- Swap Google News RSS for a paid news API for more reliable/broader coverage
- Add sentiment-over-time trend charts if tracking daily
- Add PDF/PPT export alongside the Word report
- Cache results in a small SQLite database instead of re-fetching every run
