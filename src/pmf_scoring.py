"""
pmf_scoring.py
Computes Sean Ellis PMF scores overall and by segment, plus the
disappointment-by-feature-complaint heatmap that forms the diagnostic
evidence for the PRD in Phase 2.

PMF score definition (Sean Ellis benchmark):
    % of respondents who answer "very disappointed" if the product
    disappeared tomorrow. ~40%+ is treated as a strong product-market-fit
    signal; this threshold is widely cited in GrowthHackers / Superhuman
    case studies and is used here only as a reference line, not a hard rule.
"""

import pandas as pd


PMF_BENCHMARK_THRESHOLD = 0.40


def pmf_score(df: pd.DataFrame, group_col: str | None = None) -> pd.DataFrame:
    """
    Returns PMF score (% very_disappointed) overall or grouped by group_col.
    """
    if group_col is None:
        pct_very = (df["disappointment"] == "very_disappointed").mean()
        return pd.DataFrame({"segment": ["overall"], "pmf_score": [pct_very], "n": [len(df)]})

    rows = []
    for seg, sub in df.groupby(group_col):
        pct_very = (sub["disappointment"] == "very_disappointed").mean()
        rows.append({"segment": seg, "pmf_score": pct_very, "n": len(sub)})

    out = pd.DataFrame(rows).sort_values("pmf_score", ascending=False).reset_index(drop=True)
    out["meets_benchmark"] = out["pmf_score"] >= PMF_BENCHMARK_THRESHOLD
    return out


def complaint_heatmap_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cross-tab of persona x primary_complaint, normalized within each persona,
    for the disappointment-by-feature heatmap.
    """
    ct = pd.crosstab(df["persona"], df["primary_complaint"], normalize="index")
    # Each persona only ever cites 2-3 of the ~9 possible complaint types, so
    # most columns are all-zero across every segment. Dropping those keeps the
    # heatmap focused on complaints that actually appear somewhere, instead of
    # a mostly-empty grid.
    ct = ct.loc[:, (ct != 0).any(axis=0)]
    return ct


def underserved_segments(df: pd.DataFrame, engagement_col: str = "sessions_per_week",
                          engagement_threshold: float = 5.0) -> pd.DataFrame:
    """
    Flags segments that are HIGH engagement but LOW PMF — the "underserved
    power users" pattern. This is the specific diagnostic finding that should
    feed directly into the Phase 2 PRD's problem statement.
    """
    seg_scores = pmf_score(df, group_col="persona")
    engagement = df.groupby("persona")[engagement_col].mean().rename("avg_engagement")
    merged = seg_scores.merge(engagement, left_on="segment", right_index=True)
    merged["underserved_flag"] = (
        (merged["avg_engagement"] >= engagement_threshold) &
        (~merged["meets_benchmark"])
    )
    return merged.sort_values(["underserved_flag", "avg_engagement"], ascending=[False, False])


def generate_diagnostic_summary(df: pd.DataFrame) -> str:
    """
    Produces the written finding that becomes the evidence section of the
    Phase 2 PRD. This is the single most important output of Phase 1 --
    everything downstream references this text.
    """
    overall = pmf_score(df)
    by_persona = pmf_score(df, group_col="persona")
    flagged = underserved_segments(df)
    flagged_rows = flagged[flagged["underserved_flag"]]

    lines = []
    lines.append(f"Overall PMF score: {overall['pmf_score'].iloc[0]:.0%} "
                  f"(benchmark for strong signal: {PMF_BENCHMARK_THRESHOLD:.0%}+)")
    lines.append("")
    lines.append("PMF score by segment:")
    for _, row in by_persona.iterrows():
        flag = "MEETS benchmark" if row["meets_benchmark"] else "below benchmark"
        lines.append(f"  - {row['segment']}: {row['pmf_score']:.0%} (n={row['n']}) [{flag}]")
    lines.append("")

    if not flagged_rows.empty:
        lines.append("Underserved high-engagement segments identified:")
        for _, row in flagged_rows.iterrows():
            top_complaint = (
                df[df["persona"] == row["segment"]]["primary_complaint"]
                .value_counts().idxmax()
            )
            lines.append(
                f"  - '{row['segment']}': {row['pmf_score']:.0%} PMF despite "
                f"{row['avg_engagement']:.1f} avg sessions/week. "
                f"Top cited complaint: '{top_complaint}'."
            )
    else:
        lines.append("No high-engagement / low-PMF segments detected.")

    return "\n".join(lines)


if __name__ == "__main__":
    df = pd.read_csv("data/raw/pmf_survey_responses.csv")
    print(generate_diagnostic_summary(df))