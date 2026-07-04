"""
app.py
------
Streamlit dashboard: enter a brand + competitors, fetch live news,
see sentiment comparison, and download a Word report.

IMPORTANT STREAMLIT CONCEPT: every button click reruns this entire
script from top to bottom. That means if we only keep results in a
plain local variable, clicking a SECOND button (like "Generate Word
Report") causes a rerun where the FIRST button's "if submitted:" block
no longer runs -- so the results seem to vanish, and it looks like the
second button "does nothing".

The fix: save results into st.session_state, which persists across
reruns, and read from there instead of relying on the form's submit
flag staying True forever.
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

import streamlit as st
import pandas as pd

from benchmark import run_benchmark, summarize_by_brand
from keyword_extractor import extract_keywords_by_brand
from recommendations import generate_recommendations
from report import generate_report

st.set_page_config(page_title="Competitive Sentiment Benchmark", page_icon="📊", layout="wide")
st.title("📊 Competitive Sentiment Benchmarking Tool")
st.markdown("Compare live news sentiment for a brand against its competitors.")

with st.form("benchmark_form"):
    brand_name = st.text_input("Your Brand", "Titan Watches")
    competitors_raw = st.text_input("Competitors (comma-separated)", "Noise, boAt, Fastrack, Fire-Boltt")
    context = st.text_input(
        "Industry/category keyword (optional, recommended)",
        "smartwatch",
        help='Add a word like "smartwatch" or "cosmetics" to disambiguate brand names that '
             'are also ordinary English words -- e.g. searching bare "Noise" returns articles '
             'about actual noise (traffic, complaints, signal noise), not the brand. '
             'Adding a category keyword narrows results to the right brand.'
    )
    country = st.selectbox("Country", ["IN", "US", "GB"], index=0)
    max_results = st.slider("Headlines per brand", 5, 30, 15)
    submitted = st.form_submit_button("Run Benchmark")

# Run the benchmark ONLY when the form is freshly submitted, but SAVE
# everything into session_state so it survives later button clicks.
if submitted:
    competitors = [c.strip() for c in competitors_raw.split(",") if c.strip()]

    with st.spinner("Fetching headlines and scoring sentiment..."):
        scored_df, mentions = run_benchmark(brand_name, competitors, country=country, max_results=max_results, context=context)

    if scored_df.empty:
        st.session_state["results"] = None
        st.error("No headlines found. Try a different brand name or check your internet connection.")
    else:
        summary_df = summarize_by_brand(scored_df, mentions)
        keywords_by_brand = extract_keywords_by_brand(scored_df, top_n=8)
        recs = generate_recommendations(brand_name, summary_df, keywords_by_brand)

        # Save everything needed to redraw the page, so it's still here
        # after the user clicks "Generate Word Report" later.
        st.session_state["results"] = {
            "brand_name": brand_name,
            "scored_df": scored_df,
            "summary_df": summary_df,
            "keywords_by_brand": keywords_by_brand,
            "recs": recs,
        }

# Display results if we HAVE any saved in session_state -- regardless of
# whether "submitted" is True on this particular rerun.
results = st.session_state.get("results")

if results:
    brand_name = results["brand_name"]
    scored_df = results["scored_df"]
    summary_df = results["summary_df"]
    keywords_by_brand = results["keywords_by_brand"]
    recs = results["recs"]

    st.subheader("Brand Sentiment Summary")
    st.dataframe(summary_df, width='stretch')

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Average Sentiment by Brand")
        st.bar_chart(summary_df.set_index("brand")["avg_sentiment"])
    with col2:
        st.subheader("Share of Voice (%)")
        st.bar_chart(summary_df.set_index("brand")["share_of_voice_pct"])
        st.caption("Based on total articles found per brand (uncapped), not just the sampled headlines analyzed below.")

    st.subheader("Sentiment Mix by Brand")
    mix_cols = [c for c in ["Positive", "Negative", "Neutral"] if c in summary_df.columns]
    if mix_cols:
        st.bar_chart(summary_df.set_index("brand")[mix_cols])

    st.subheader("Top Topics per Brand")
    kw_cols = st.columns(len(keywords_by_brand)) if keywords_by_brand else []
    for col, (brand, kws) in zip(kw_cols, keywords_by_brand.items()):
        with col:
            st.markdown(f"**{brand}**")
            for word, count in kws[:6]:
                st.write(f"- {word} ({count})")

    st.subheader("💡 Recommendations")
    for r in recs:
        st.markdown(f"- {r}")

    st.subheader("Recent Headlines")
    st.dataframe(
        scored_df[["brand", "headline", "label", "compound", "source", "published"]],
        width='stretch'
    )

    st.subheader("📄 Export")
    if st.button("Generate Word Report"):
        path = generate_report(brand_name, scored_df, summary_df, keywords_by_brand, recs)
        st.session_state["report_path"] = path
        st.success("Report generated below ⬇️")

    # Show the download button separately, ALSO backed by session_state,
    # so it doesn't disappear on the next rerun either.
    report_path = st.session_state.get("report_path")
    if report_path and os.path.exists(report_path):
        with open(report_path, "rb") as f:
            st.download_button("Download Report (.docx)", f, file_name="benchmark_report.docx")
