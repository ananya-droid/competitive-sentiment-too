"""
report.py
---------
Generates a simple, clean Word (.docx) report summarizing the
competitive sentiment benchmark — the kind of one-pager you could
actually hand to a stakeholder.
"""

from datetime import datetime
from docx import Document
from docx.shared import Pt, Inches
import pandas as pd


def generate_report(brand_name: str, scored_df: pd.DataFrame, summary_df: pd.DataFrame,
                     keywords_by_brand: dict = None, recommendations: list = None,
                     output_path: str = "reports/benchmark_report.docx"):
    doc = Document()

    # Title
    title = doc.add_heading(f"Competitive Sentiment Benchmark: {brand_name}", level=0)

    doc.add_paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y')}")
    doc.add_paragraph(
        f"This report compares recent news sentiment for {brand_name} against its "
        f"competitors, based on {len(scored_df)} headlines collected from Google News."
    )

    # Executive summary
    doc.add_heading("Executive Summary", level=1)
    if not summary_df.empty:
        best = summary_df.iloc[0]
        worst = summary_df.iloc[-1]
        doc.add_paragraph(
            f"Of the brands analyzed, {best['brand']} currently shows the most positive "
            f"news sentiment (average score: {best['avg_sentiment']:.2f}), while "
            f"{worst['brand']} shows the least positive sentiment "
            f"(average score: {worst['avg_sentiment']:.2f})."
        )

    # Summary table
    doc.add_heading("Brand Sentiment Summary", level=1)
    if not summary_df.empty:
        table = doc.add_table(rows=1, cols=len(summary_df.columns))
        table.style = "Light Grid Accent 1"
        hdr_cells = table.rows[0].cells
        for i, col in enumerate(summary_df.columns):
            hdr_cells[i].text = str(col)

        for _, row in summary_df.iterrows():
            cells = table.add_row().cells
            for i, col in enumerate(summary_df.columns):
                val = row[col]
                cells[i].text = f"{val:.2f}" if isinstance(val, float) else str(val)

    # Recommendations
    if recommendations:
        doc.add_heading("Insights & Recommendations", level=1)
        for line in recommendations:
            doc.add_paragraph(line, style="List Bullet")

    # Top topics per brand
    if keywords_by_brand:
        doc.add_heading("Top Topics by Brand", level=1)
        for brand, kws in keywords_by_brand.items():
            doc.add_heading(brand, level=2)
            if kws:
                terms = ", ".join([f"{word} ({count})" for word, count in kws[:8]])
                doc.add_paragraph(terms)
            else:
                doc.add_paragraph("No distinct topics found.")

    # Sample headlines
    doc.add_heading("Sample Headlines", level=1)
    for brand in scored_df["brand"].unique():
        doc.add_heading(brand, level=2)
        brand_rows = scored_df[scored_df["brand"] == brand].head(5)
        for _, row in brand_rows.iterrows():
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(f"[{row['label']}] ").bold = True
            p.add_run(row["headline"])

    import os
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    print(f"Report saved to {output_path}")
    return output_path
