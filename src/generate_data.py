"""
generate_data.py Generates a synthetic Sean Ellis PMF survey dataset across multiple personas.

Why synthetic, and why it's still credible:
- No real product/user base to survey, so we simulate ~500 respondents.
- Distributions are calibrated against publicly published PMF benchmarks
  (Sean Ellis / GrowthHackers case studies: ~40%+ "very disappointed" = strong PMF signal)
  so the numbers aren't arbitrary.
- Each persona has a DIFFERENT underlying disappointment distribution and
  feature-complaint pattern. This is what makes the segment diagnostic in
  pmf_scoring.py meaningful instead of just noise.
"""

import uuid
import numpy as np
import pandas as pd

np.random.seed(42)

N_RESPONSES = 500

# ---------------------------------------------------------------------------
# Persona definitions
# ---------------------------------------------------------------------------
# weight: share of total respondents
# disappointment_probs: [very, somewhat, not] disappointed probabilities
# feature_complaints: features this persona is most likely to cite as a gap
PERSONAS = {
    "power_user": {
        "weight": 0.18,
        "disappointment_probs": [0.58, 0.32, 0.10],
        "channel": ["organic_search", "referral", "community"],
        "feature_complaints": ["advanced_filters", "api_access", "integrations"],
        "tenure_days_range": (180, 720),
        "sessions_per_week_range": (8, 25),
    },
    "casual_user": {
        "weight": 0.32,
        "disappointment_probs": [0.33, 0.45, 0.22],
        "channel": ["paid_social", "organic_search", "referral"],
        "feature_complaints": ["onboarding", "pricing", "performance"],
        "tenure_days_range": (30, 300),
        "sessions_per_week_range": (1, 5),
    },
    "trial_user": {
        "weight": 0.25,
        "disappointment_probs": [0.21, 0.39, 0.40],
        "channel": ["paid_social", "paid_search", "content_marketing"],
        "feature_complaints": ["onboarding", "pricing", "value_clarity"],
        "tenure_days_range": (1, 14),
        "sessions_per_week_range": (1, 4),
    },
    "churned_user": {
        "weight": 0.15,
        "disappointment_probs": [0.14, 0.28, 0.58],
        "channel": ["paid_social", "organic_search"],
        "feature_complaints": ["performance", "pricing", "missing_feature"],
        "tenure_days_range": (15, 400),
        "sessions_per_week_range": (0, 2),
    },
    "new_power_track": {
        # Underserved segment deliberately planted: high engagement, low PMF.
        # This is the diagnostic "finding" that the PRD in Phase 2 responds to.
        "weight": 0.10,
        "disappointment_probs": [0.19, 0.33, 0.48],
        "channel": ["referral", "community"],
        "feature_complaints": ["collaboration", "mobile_experience", "integrations"],
        "tenure_days_range": (20, 90),
        "sessions_per_week_range": (6, 14),
    },
}

DISAPPOINTMENT_LABELS = ["very_disappointed", "somewhat_disappointed", "not_disappointed"]


def _sample_persona_rows(persona_name: str, cfg: dict, n: int) -> pd.DataFrame:
    disappointment = np.random.choice(DISAPPOINTMENT_LABELS, size=n, p=cfg["disappointment_probs"])
    channel = np.random.choice(cfg["channel"], size=n)
    complaint = np.random.choice(cfg["feature_complaints"], size=n)
    tenure = np.random.randint(cfg["tenure_days_range"][0], cfg["tenure_days_range"][1] + 1, size=n)
    sessions = np.random.randint(cfg["sessions_per_week_range"][0], cfg["sessions_per_week_range"][1] + 1, size=n)

    return pd.DataFrame({
        "respondent_id": [str(uuid.uuid4()) for _ in range(n)],
        "persona": persona_name,
        "disappointment": disappointment,
        "acquisition_channel": channel,
        "primary_complaint": complaint,
        "tenure_days": tenure,
        "sessions_per_week": sessions,
    })


def generate_survey_data(n_total: int = N_RESPONSES) -> pd.DataFrame:
    frames = []
    allocated = 0
    persona_names = list(PERSONAS.keys())

    for i, name in enumerate(persona_names):
        cfg = PERSONAS[name]
        if i == len(persona_names) - 1:
            n = n_total - allocated  # last persona absorbs rounding remainder
        else:
            n = int(round(cfg["weight"] * n_total))
            allocated += n
        frames.append(_sample_persona_rows(name, cfg, n))

    df = pd.concat(frames, ignore_index=True)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)  # shuffle
    return df


if __name__ == "__main__":
    df = generate_survey_data()
    out_path = "data/raw/pmf_survey_responses.csv"
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} synthetic survey responses -> {out_path}")
    print(df["persona"].value_counts())