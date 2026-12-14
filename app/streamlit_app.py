"""
streamlit_app.py
Single-app presentation layer for the PMF -> PRD -> Launch Validation case
study. Three tabs, read top to bottom, tell one continuous product story:

    1. PMF Diagnostic   -- the evidence
    2. PRD & Metric Tree -- the response to that evidence
    3. Launch Validation -- whether the response worked, judged against
                           thresholds set before the results existed

Run with: streamlit run app/streamlit_app.py  (from the project root)
"""

import sys
import os
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# Make src/ importable regardless of where streamlit is launched from
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from pmf_scoring import pmf_score, underserved_segments, complaint_heatmap_data, generate_diagnostic_summary
from launch_simulation import run_launch_validation, GO_THRESHOLD, CONDITIONAL_GO_LOWER

st.set_page_config(page_title="PMF to Launch Case Study", layout="wide")

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "pmf_survey_responses.csv")

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

df = load_data()

st.title("From PMF Diagnostic to Launch Decision")
st.caption(
    "A synthetic end-to-end product analytics case study: survey diagnostic -> "
    "PRD -> metric tree -> pre-registered launch validation."
)

tab1, tab2, tab3 = st.tabs(["1. PMF Diagnostic", "2. PRD & Metric Tree", "3. Launch Validation"])

# [STRIPPED 75 bytes]
# TAB 1 -- PMF Diagnostic
# [STRIPPED 75 bytes]
with tab1:
    st.header("PMF Score by Segment")
    st.markdown(
        "PMF score = % of respondents who said they'd be **very disappointed** "
        "if the product disappeared (Sean Ellis benchmark: 40%+ = strong signal)."
    )

    seg_scores = pmf_score(df, group_col="persona")
    fig = px.bar(
        seg_scores, x="segment", y="pmf_score", color="meets_benchmark",
        text=seg_scores["pmf_score"].apply(lambda x: f"{x:.0%}"),
        labels={"pmf_score": "PMF Score", "segment": "Segment"},
        color_discrete_map={True: "#2E7D32", False: "#C62828"},
    )
    fig.add_hline(y=0.40, line_dash="dash", annotation_text="40% benchmark")
    fig.update_layout(yaxis_tickformat=".0%")
    st.plotly_chart(fig, width="stretch")

    st.subheader("Underserved Segment Check")
    st.markdown("High engagement + low PMF = sticky but not loved. This is the signal worth acting on.")
    flagged = underserved_segments(df)
    st.dataframe(
        flagged.style.format({"pmf_score": "{:.0%}", "avg_engagement": "{:.1f}"}),
        width="stretch",
    )

    st.subheader("Complaint Heatmap by Segment")
    heatmap_data = complaint_heatmap_data(df)
    fig2 = px.imshow(
        heatmap_data, text_auto=True, color_continuous_scale="Reds",
        labels={"x": "Primary Complaint", "y": "Segment", "color": "Share"},
    )
    st.plotly_chart(fig2, width="stretch")

    st.subheader("Written Diagnostic Summary")
    st.code(generate_diagnostic_summary(df), language=None)

# [STRIPPED 75 bytes]
# TAB 2 -- PRD & Metric Tree
# [STRIPPED 75 bytes]
with tab2:
    st.header("PRD: Mobile Collaboration Experience for High-Engagement New Users")
    st.markdown(
        "> Built directly from the Tab 1 finding: the `new_power_track` segment "
        "scores 20% PMF despite 10.2 avg sessions/week, with `mobile_experience` "
        "as the top complaint."
    )

    prd_path = os.path.join(os.path.dirname(__file__), "..", "docs", "PRD.md")
    with open(prd_path, "r", encoding="utf-8") as f:
        st.markdown(f.read())

    st.divider()
    st.header("Metric Tree")
    st.markdown(
        "North Star -> Input metrics -> Diagnostic metrics, with guardrails watched "
        "alongside. See `docs/metric_tree.md` for the full Mermaid diagram "
        "(renders natively on 【entity-GitHub¦canonical_name=GitHub】)."
    )
    metric_tree_path = os.path.join(os.path.dirname(__file__), "..", "docs", "metric_tree.md")
    with open(metric_tree_path, "r", encoding="utf-8") as f:
        st.markdown(f.read())

# [STRIPPED 75 bytes]
# TAB 3 -- Launch Validation
# [STRIPPED 75 bytes]
with tab3:
    st.header("Launch Validation: Did the Mobile Collaboration Feature Work?")
    st.markdown(
        "Thresholds below were written into the PRD **before** any post-launch "
        "data was generated or reviewed. Pick a scenario to see how the "
        "pre-registered decision framework responds."
    )

    effect_size = st.select_slider(
        "Simulated feature impact",
        options=["none", "weak", "moderate", "strong"],
        value="moderate",
    )
    seed = st.number_input("Random seed (for reproducibility)", value=7, step=1)

    np.random.seed(int(seed))
    result = run_launch_validation(baseline_csv=DATA_PATH, effect_size=effect_size)

    col1, col2, col3 = st.columns(3)
    col1.metric("Baseline PMF", f"{result['baseline_pmf']:.0%}")
    col2.metric("Post-launch PMF", f"{result['post_pmf']:.0%}",
                delta=f"{(result['post_pmf'] - result['baseline_pmf']):+.0%}")
    col3.metric("p-value", f"{result['p_value']:.3f}")

    decision_color = {"GO": "green", "CONDITIONAL GO": "orange", "NO-GO": "red"}[result["decision"]]
    st.markdown(f"### Decision: :{decision_color}[{result['decision']}]")
    st.markdown(result["reason"])

    st.caption(
        f"GO threshold: {GO_THRESHOLD:.0%} | Conditional GO floor: {CONDITIONAL_GO_LOWER:.0%} | "
        f"Test: two-proportion z-test (correct for comparing two percentages, "
        f"not a t-test which is for comparing means)."
    )