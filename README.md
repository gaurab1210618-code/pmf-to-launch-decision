# PMF-Driven Feature Launch Case Study

A product analytics case study: PMF survey diagnostic → scoped PRD → metric
tree → pre-registered statistical launch validation.

**Live app:** [Add Streamlit link here]
**Full write-up:** [docs/case_study.md](docs/case_study.md)

## The Finding

A simulated Sean Ellis PMF survey (n=500) showed overall PMF at **27%**, but
segmentation surfaced one actionable pattern: `power_user` scored **59%**
PMF, while `new_power_track` — high-engagement users in their first 20-90
days — scored only **20%** PMF despite averaging 10.2 sessions/week, with
`mobile_experience` as their top complaint.

The resulting PRD proposed a scoped mobile collaboration fix with
pre-registered thresholds (GO ≥35% / CONDITIONAL GO 28-35% / NO-GO <28%).
The simulated launch moved PMF from 20% to 25% (p=0.533) — not
statistically significant — so the pre-registered framework returned a
**NO-GO**, correctly flagging that the result couldn't be distinguished
from noise given the small sample size.

## Run Locally

```bash
# Windows, from project root
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## Repo Structure

```
data/raw/pmf_survey_responses.csv   # synthetic survey data
src/generate_data.py                # persona-based survey simulation
src/pmf_scoring.py                  # PMF scoring + segment diagnostic
src/launch_simulation.py            # post-launch stats + go/no-go
app/streamlit_app.py                # interactive 3-tab Streamlit app
docs/PRD.md                         # product requirements doc
docs/metric_tree.md                 # North Star / input / guardrail metrics
docs/case_study.md                  # full narrative write-up 
```

## Note on Data

All data in this project — survey responses and post-launch results — is
synthetically generated to demonstrate the analytical methodology (survey
segmentation, PRD structure, pre-registered decision frameworks, correct
statistical testing). No real product or user data is used.