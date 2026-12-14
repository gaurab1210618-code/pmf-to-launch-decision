# PRD: Mobile Collaboration Experience for High-Engagement New Users

**Status:** Draft for review
**Owner:** [Your Name]
**Date:** December 2026

---

## 1. Problem Statement

Our PMF diagnostic (Sean Ellis survey, n=500) shows overall product-market fit at
**27%**, below the 40% threshold associated with strong fit.

Segment-level analysis surfaces one specific, actionable pattern: the
**`new_power_track`** segment — users in their first 20–90 days who already
average **10.2 sessions/week** (higher than our established `power_user`
segment's engagement floor) — scores only **20% PMF**, far below their
engagement would predict.

This is the classic "active but unsatisfied" pattern: high usage without
attachment. Left unaddressed, this segment is a high-risk churn pool — they're
using the product enough to form a habit, but not enough is working for them
to recommend or stay long-term.

The top cited complaint among this segment is **`mobile_experience`**,
followed by `integrations` and `collaboration` gaps.

**Why this matters now:** this segment behaves like our best long-term users
(power_user) in engagement terms, within their first 90 days. If we can close
the satisfaction gap while engagement is already high, we convert a
high-risk-but-high-potential segment into our next power_user cohort — rather
than losing them to churn once the novelty of onboarding wears off.

## 2. Proposed Solution

Ship a focused mobile collaboration improvement targeting the specific gap
this segment cites, rather than a broad mobile overhaul:

- Real-time collaborative editing/viewing on mobile (currently desktop-only
  or degraded on mobile)
- Push notifications for collaborator activity (currently email-only or absent)
- Mobile-optimized sharing flow (reduce steps to invite/share from mobile)

Scope is deliberately narrow: this PRD does **not** attempt to fix pricing,
onboarding, or the churned_user segment's complaints. Those are separate,
lower-priority findings from the same diagnostic and are out of scope here.

## 3. Success Metrics

**Primary (North Star for this launch):**
- PMF score for `new_power_track` segment, next survey cycle: **20% → 35%+**
  (target: closing half the gap to the 40% benchmark within one quarter)

**Input metrics (what we expect to move first, and fastest):**
- Mobile session frequency within the segment (sessions/week)
- Mobile collaboration feature adoption rate (% of segment using the new
  mobile collaboration flow within 14 days of exposure)
- Mobile-initiated share/invite completion rate

**Diagnostic metrics (explain *why* the primary metric moved or didn't):**
- Mobile crash/error rate during collaboration sessions
- Time-to-first-collaborative-action on mobile
- `mobile_experience` complaint rate in subsequent PMF surveys

## 4. Guardrail Metrics

Metrics that must **not** regress as a side effect of this launch:

- Desktop session frequency (segment should not simply shift engagement,
  it should grow)
- Overall app crash rate (any platform)
- `power_user` segment PMF score (must hold ≥ 55%, no regression from
  reallocating engineering focus)

## 5. Risks and Open Questions

- **Risk:** Mobile collaboration is a known hard engineering problem
  (sync conflicts, offline state). Scope may need to shrink to read-only
  real-time updates for v1.
- **Risk:** 14-day adoption window may be too short to detect a genuine
  PMF shift, which is typically measured over a full survey cycle (90 days).
- **Open question:** Is the `integrations` complaint actually a prerequisite
  for mobile collaboration to matter to this segment, or a separate
  unrelated gap? (Needs qualitative follow-up — out of scope for this
  quantitative diagnostic.)
- **Open question:** Sample size for `new_power_track` (n=50) is the
  smallest segment in the survey. Treat the 20% PMF figure as directionally
  reliable, not precise — worth re-running the survey with a larger n
  before committing significant engineering investment.

## 6. Go/No-Go Decision Framework (pre-registered)

Defined **before** launch simulation results are reviewed, per Phase 1
methodology:

- **GO** if post-launch `new_power_track` PMF score ≥ 35% AND no guardrail
  metric regresses beyond 5% relative to baseline.
- **CONDITIONAL GO** if PMF score improves but lands between 28–35% — ship
  with continued monitoring, no further investment until next cycle confirms
  trend.
- **NO-GO** if PMF score stays below 28% OR any guardrail metric regresses
  beyond 5% — roll back and revisit problem framing (the gap may not
  actually be mobile-specific).