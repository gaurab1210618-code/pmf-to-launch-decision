# Metric Tree: Mobile Collaboration Launch

This renders automatically on GitHub (no export needed) because it's a
Mermaid code block.

```mermaid
graph TD
    NS["North Star:<br/>new_power_track PMF Score<br/>(20% to 35%+ target)"]

    I1["Input: Mobile collaboration<br/>feature adoption rate"]
    I2["Input: Mobile-initiated<br/>share/invite completion rate"]
    I3["Input: Mobile session<br/>frequency (segment)"]

    D1["Diagnostic: Time-to-first-<br/>collaborative-action (mobile)"]
    D2["Diagnostic: Mobile crash/error<br/>rate during collaboration"]
    D3["Diagnostic: mobile_experience<br/>complaint rate (next survey)"]

    G1["Guardrail: Desktop session<br/>frequency (no cannibalization)"]
    G2["Guardrail: Overall app<br/>crash rate"]
    G3["Guardrail: power_user segment<br/>PMF score (hold >=55%)"]

    NS --> I1
    NS --> I2
    NS --> I3

    I1 --> D1
    I1 --> D2
    I3 --> D3

    NS -.watch.-> G1
    NS -.watch.-> G2
    NS -.watch.-> G3
```

## How to read this

- **North Star** is the one number this launch is judged on — the PMF
  score for the specific segment the PRD targets. Not overall PMF, not
  revenue — a narrow, segment-specific metric, because that's the gap
  this launch is scoped to close.
- **Input metrics** are the levers we directly build for. If these don't
  move, the feature isn't being used as intended and the North Star won't
  move either — these are the first thing to check post-launch.
- **Diagnostic metrics** explain *why* an input metric is or isn't moving.
  If adoption is low, time-to-first-action and crash rate tell you whether
  it's a discovery problem or a quality problem.
- **Guardrails** are watched, not optimized for. They exist to catch harm
  caused by chasing the North Star too aggressively (e.g., cannibalizing
  desktop usage instead of growing total engagement).

This structure — North Star, two layers under it, guardrails off to the
side — is the standard shape product teams use (Spotify, Amplitude, and
most PM training programs teach a version of this). Knowing *why* each
metric sits where it does, not just that it does, is what differentiates
this from a flat metrics list.