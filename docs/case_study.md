# Case Study: From PMF Diagnostic to a Pre-Registered Launch Decision

**A product analytics case study — survey diagnostic → PRD → metric tree → launch validation.**

Live app: [add your Streamlit Community Cloud link here]
Repo: [add your GitHub link here]

---

## The Problem

Most product analytics portfolios stop at a dashboard. This project goes one
step further: it simulates the full loop a product analyst actually works
in — **find a problem in the data, propose a specific response, define how
success will be measured before you launch, and then judge the result
against thresholds you can't retroactively move.**

Everything here is built on synthetic data (I didn't have a live product to
survey), but the methodology — survey design, segmentation, PRD structure,
metric tree, and pre-registered decision framework — is the same discipline
used in production product teams.

## Step 1: The Diagnostic

I simulated a Sean Ellis PMF survey (n=500) across 5 user personas, each with
a distinct engagement and satisfaction profile. The topline number — **27%
overall PMF**, against the commonly cited 40% strong-fit benchmark — wasn't
the interesting part. The interesting part showed up when I broke it down by
segment:

| Segment | PMF Score | Avg Engagement (sessions/week) |
|---|---|---|
| power_user | 59% | 16.0 |
| casual_user | 27% | 2.9 |
| **new_power_track** | **20%** | **10.2** |
| trial_user | 17% | 2.4 |
| churned_user | 13% | 1.1 |

`new_power_track` — users in their first 20-90 days — stood out: their
engagement (10.2 sessions/week) already exceeds the engagement floor of the
established `power_user` segment, but their PMF score is barely above
`trial_user`. High usage, low attachment. That combination — not the
headline PMF number — is the actual finding worth acting on, because it's a
specific, addressable gap rather than a vague "satisfaction is low"
observation.

Cross-referencing their complaint data pointed to a concrete cause:
`mobile_experience` was their top-cited complaint.

## Step 2: The Response

I wrote a PRD scoped narrowly around that one finding — a mobile
collaboration feature, not a general "improve mobile" initiative. The PRD
intentionally left out the `churned_user` and `trial_user` segments' own
complaints (pricing, onboarding) because mixing multiple findings into one
launch makes it impossible to attribute results to any single change.

The PRD defined:
- A **North Star** specific to the targeted segment (`new_power_track` PMF
  score, 20% → 35%+), not a company-wide metric
- **Input metrics** (adoption rate, mobile session frequency) that would move
  first and explain whether the feature was actually being used
- **Guardrail metrics** (desktop session frequency, `power_user` PMF) to
  catch the feature succeeding at the cost of cannibalizing something else
- A **pre-registered go/no-go framework** — GO at ≥35%, CONDITIONAL GO at
  28-35%, NO-GO below 28%, all guardrail-gated — written down *before* any
  post-launch data existed.

The metric tree (rendered as a Mermaid diagram, viewable directly on GitHub)
makes the relationship between these layers explicit: North Star, two tiers
of supporting metrics, guardrails watched alongside rather than optimized
for.

## Step 3: The Validation — and Why the Result Matters More Than a Clean Win

I simulated a post-launch re-survey and ran a two-proportion z-test
(the correct test for comparing two percentages, not a t-test, which
compares means) against the baseline.

**Result: PMF moved from 20% to 25% — but p = 0.533.** Not remotely
significant. Applying the pre-registered framework mechanically, without
reinterpreting it after seeing the number, the decision is **NO-GO**: 25%
sits below the 28% floor, and the small sample (n=50 baseline, n=60
post-launch) can't distinguish a real effect from noise.

This is arguably the most useful outcome the project could have produced.
A clean GO would have been a tidier story but a worse demonstration of the
actual skill: the PRD itself flagged, in its own Risks section, that
`new_power_track`'s n=50 was the smallest segment in the survey and the
finding should be treated as "directionally reliable, not precise." The
validation step confirmed that caution was warranted — which is exactly
what a pre-registered framework is supposed to do: prevent the team from
talking itself into a launch decision the data doesn't actually support.

The project includes a slider to replay this with `none` / `weak` /
`moderate` / `strong` simulated effect sizes, so the full range of outcomes
— including a `strong` scenario that lands right at the edge of
significance (p=0.055) — is explorable rather than fixed to one result.

## What This Project Demonstrates

- **Survey methodology and segmentation** — not just computing one PMF
  number, but structuring data collection so segment-level patterns are
  discoverable
- **Scoped, evidence-driven PRD writing** — a problem statement that quotes
  the diagnostic directly, with before/after projections
- **Metric tree design** — North Star, input, diagnostic, and guardrail
  metrics, and the reasoning for why each sits where it does
- **Correct statistical testing** — two-proportion z-test for proportions,
  explicit p-value interpretation, honest handling of a non-significant
  result
- **Pre-registration discipline** — decision thresholds fixed before results
  exist, enforced mechanically in code rather than judged after the fact
- **End-to-end traceability** — every number in the PRD and the final
  decision can be traced back to a specific function in the codebase

## Tech Stack

Python (Pandas, NumPy, SciPy), Streamlit, Plotly. No paid tools or APIs —
the entire pipeline from synthetic data generation through the final
decision runs locally at zero cost.

## Repo Structure

```
pmf-to-launch-case/
├── data/raw/pmf_survey_responses.csv   # synthetic survey data
├── src/
│   ├── generate_data.py                # persona-based survey simulation
│   ├── pmf_scoring.py                  # PMF scoring + segment diagnostic
│   └── launch_simulation.py            # post-launch stats + go/no-go
├── app/streamlit_app.py                # interactive 3-tab case study
├── docs/
│   ├── PRD.md
│   ├── metric_tree.md
│   └── case_study.md                   # this file
└── requirements.txt
```