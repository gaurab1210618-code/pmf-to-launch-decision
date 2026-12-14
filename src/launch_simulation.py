"""
launch_simulation.py
Simulates a post-launch PMF re-survey of the new_power_track segment after
shipping the mobile collaboration feature from the PRD, then applies the
pre-registered go/no-go thresholds defined in docs/PRD.md section 6.

Why "pre-registered" matters here (and is worth saying explicitly in an
interview): the GO / CONDITIONAL GO / NO-GO thresholds were written into the
PRD BEFORE this script generates or looks at any post-launch numbers. That
ordering is the whole point -- it's what stops a team from quietly moving the
goalposts to justify a launch after the fact. This script enforces that
ordering in code: the thresholds are hardcoded constants, imported from the
PRD's own language, not derived from the simulated results.
"""

import numpy as np
import pandas as pd
from scipy import stats

from pmf_scoring import pmf_score, PMF_BENCHMARK_THRESHOLD

np.random.seed(7)

# ---------------------------------------------------------------------------
# Pre-registered thresholds (copied verbatim from docs/PRD.md section 6)
# ---------------------------------------------------------------------------
GO_THRESHOLD = 0.35
CONDITIONAL_GO_LOWER = 0.28
CONDITIONAL_GO_UPPER = 0.35
GUARDRAIL_MAX_REGRESSION = 0.05  # 5% relative regression tolerance

BASELINE_SEGMENT = "new_power_track"
N_POST_RESPONDENTS = 60  # slightly larger than baseline's n=50, per PRD's own
                          # open question about undersized sample


def simulate_post_launch_survey(effect_size: str = "moderate") -> pd.DataFrame:
    """
    Simulates a post-launch PMF re-survey for the new_power_track segment.
    effect_size controls how much the mobile collaboration feature is
    assumed to have moved disappointment scores -- 'none', 'weak',
    'moderate', or 'strong'. 'moderate' is calibrated to produce a modest,
    often statistically ambiguous lift -- deliberately, since a genuinely
    uncertain result (small sample, borderline significance) is more
    representative of real launches than a clean GO or NO-GO, and is more
    useful to practice interpreting.
    """
    effect_map = {
        "none":     [0.20, 0.33, 0.47],
        "weak":     [0.27, 0.38, 0.35],
        "moderate": [0.32, 0.40, 0.28],
        "strong":   [0.42, 0.38, 0.20],
    }
    probs = effect_map[effect_size]
    disappointment = np.random.choice(
        ["very_disappointed", "somewhat_disappointed", "not_disappointed"],
        size=N_POST_RESPONDENTS, p=probs,
    )
    return pd.DataFrame({
        "persona": BASELINE_SEGMENT,
        "disappointment": disappointment,
    })


def two_proportion_z_test(baseline_df: pd.DataFrame, post_df: pd.DataFrame) -> dict:
    """
    Tests whether the % 'very_disappointed' differs significantly between
    baseline and post-launch samples, using a two-proportion z-test.
    (A t-test is for continuous means; PMF score is a proportion, so the
    correct test is a proportion z-test -- worth knowing the distinction
    if asked in an interview.)
    """
    n1 = len(baseline_df)
    x1 = (baseline_df["disappointment"] == "very_disappointed").sum()
    n2 = len(post_df)
    x2 = (post_df["disappointment"] == "very_disappointed").sum()

    p1, p2 = x1 / n1, x2 / n2
    p_pool = (x1 + x2) / (n1 + n2)
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se if se > 0 else 0.0
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))

    return {
        "baseline_pmf": p1, "post_pmf": p2, "z_stat": z, "p_value": p_value,
        "n_baseline": n1, "n_post": n2,
    }


def apply_go_no_go(post_pmf: float, guardrail_breached: bool = False) -> dict:
    """
    Applies the PRD's pre-registered decision framework. This function
    deliberately takes only the numbers it needs -- it has no access to
    "how we feel about the launch" -- the point of pre-registration is that
    the decision follows mechanically from the thresholds already written
    down, not from post-hoc judgment.
    """
    if guardrail_breached:
        decision = "NO-GO"
        reason = "A guardrail metric regressed beyond the 5% tolerance, overriding the PMF result."
    elif post_pmf >= GO_THRESHOLD:
        decision = "GO"
        reason = f"Post-launch PMF ({post_pmf:.0%}) met or exceeded the {GO_THRESHOLD:.0%} GO threshold."
    elif CONDITIONAL_GO_LOWER <= post_pmf < CONDITIONAL_GO_UPPER:
        decision = "CONDITIONAL GO"
        reason = (f"Post-launch PMF ({post_pmf:.0%}) improved but landed in the "
                   f"{CONDITIONAL_GO_LOWER:.0%}-{CONDITIONAL_GO_UPPER:.0%} range. "
                   f"Ship with continued monitoring; no further investment until next cycle confirms trend.")
    else:
        decision = "NO-GO"
        reason = f"Post-launch PMF ({post_pmf:.0%}) stayed below the {CONDITIONAL_GO_LOWER:.0%} floor."
    return {"decision": decision, "reason": reason}


def run_launch_validation(baseline_csv: str = "data/raw/pmf_survey_responses.csv",
                           effect_size: str = "moderate",
                           guardrail_breached: bool = False) -> dict:
    full_df = pd.read_csv(baseline_csv)
    baseline_df = full_df[full_df["persona"] == BASELINE_SEGMENT]

    post_df = simulate_post_launch_survey(effect_size=effect_size)
    test_result = two_proportion_z_test(baseline_df, post_df)
    decision = apply_go_no_go(test_result["post_pmf"], guardrail_breached=guardrail_breached)

    return {**test_result, **decision}


if __name__ == "__main__":
    result = run_launch_validation(effect_size="moderate")
    print("=== Launch Validation: Mobile Collaboration Feature ===\n")
    print(f"Baseline PMF ({BASELINE_SEGMENT}, n={result['n_baseline']}): {result['baseline_pmf']:.0%}")
    print(f"Post-launch PMF (n={result['n_post']}): {result['post_pmf']:.0%}")
    print(f"Two-proportion z-test: z={result['z_stat']:.2f}, p={result['p_value']:.3f}")
    print(f"\nDecision: {result['decision']}")
    print(f"Reason: {result['reason']}")