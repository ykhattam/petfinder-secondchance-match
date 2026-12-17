# Decision log — petfinder-ai-fur-good

## ADR-001 — 2026-12-16 — Enter the competition (GO)

**Context:** Fresh competition proposal. Gate 0 executed at `gate0/` with evidence.
Track A PROCEED; B3/B4/B5/B8 PASS; B1/B2/B6/B7 UNKNOWN; no honeypot condition
(no leaderboard, reward live at $50k).

**Decision:** Enter and begin. Owner instruction: *"Start it completely and do not
worry about the other projects"*; rule acceptance explicitly authorized.

**Consequences:** Rules accepted via Kaggle website (CLI cannot accept); data
downloaded only after that. No paid compute or cloud spend authorized. Remaining
Gate 0 UNKNOWNs become Phase 0 work items.

## ADR-002 — 2026-12-16 — Q1 slot reassigned to PetFinder

**Context:** `Q1_2027_TARGET_DECISION.md` (2026-12-03) named GGA as Jan 21 – Apr 18
slot owner; GGA entered, rank 308, deadline 2027-03-01 (one day after PetFinder).

**Decision:** By explicit owner instruction, PetFinder becomes the active target;
GGA remains entered and preserved but paused. Recorded in `Q1_2027_TARGET_DECISION.md`
and `INDEX.md`. No files from other projects were deleted or modified.

## ADR-003 — 2026-12-16 — Build for near-zero cost / category awards

**Context:** Operating Cost is 10% of rubric; Budget Deployment and Community
Engagement awards are each $5,000; judges favour classical ML, cached outputs and
client-side inference.

**Decision:** Default architecture is static hosting + browser/ONNX inference with
a hard spend cap; no paid API in the required live path. Simulated sponsor/payment
hooks only. Main-track aspiration does not justify paid infrastructure.

## ADR-004 — 2026-12-16 — Product concept: SecondChance Match + Profile Polish

Core = urgency-ranked simulated sponsor matching; premium layer = Profile Builder.
Both share one trained model. Target = `AdoptionSpeed >= 3` from the public historical
dataset; competition catalogue is the unlabelled serving set. See `docs/PRODUCT_CONCEPTS.md`.

## ADR-005 — 2026-12-17 — Keep one feature, reject two experiments

Context: external research (`docs/RESEARCH_NOTES.md`) suggested shelter aggregates,
breed target encoding and rank-averaged ensembles.

Decision: keep the label-free transductive `rescuer_count` feature (local grouped AUC
0.687 -> 0.696). Reject OOF breed target encoding (no gain) and rank-averaged
HistGB+ExtraTrees+logistic ensemble (0.689, worse ECE). Reject image models: no
downloaded training images and no free GPU path; they would weaken the cost category.

## ADR-006 — 2026-12-17 — Bounded, auditable simulated ledger

Adopt a declared RM100/day sponsor pool, two verified pledges per device per day,
dedupe + velocity limits, and a pledged -> verified -> paid state machine. Add a free
listing coach with three concrete fixes and explicit non-causal wording, an impact
dashboard, and tangible premium features. All money remains simulated; no real payment
or identity system is implied. Sources in `docs/RESEARCH_NOTES.md`.

## ADR-007 — 2026-12-17 — Target = long-stay risk (`AdoptionSpeed == 4`)

Context: 80 public notebooks already exist for this competition; the strongest report
~0.75–0.78 grouped AUC on long-stay risk, while our `>=3` target gave 0.696. Identical
pipeline with `==4` gives **0.7627** (95% shelter-cluster bootstrap CI 0.742–0.785) and
log-loss 0.504 vs 0.632.

Decision: switch the target. Product framing becomes "which pet would wait 90+ days —
fund it now", a better funding-prioritisation story matching prior PetFinder winners.
Rejected after measurement: sentiment lexicon and typed-token TF-IDF (both slightly
worse). Do not train on raw donation data (MDCC is CC BY-NC); cite published impact-scale
figures only. Disclose AI-assisted development in the Writeup per the verified host FAQ.
Executed public Kaggle v5 run: AUC 0.7579; v6 blend: 0.761, CI [0.738, 0.784], ECE 0.0215.

## ADR-008 — 2026-12-17 — Ship the probability blend

Context: LightGBM (15 leaves) reached 0.766 local AUC vs HistGB 0.763; probability
averaging the two reached 0.7675 with better log-loss (0.500) and Brier (0.165).
Rank averaging gave 0.768 but ECE 0.22 — rejected. Shelter-count quantile binning
research-backed on 2019 QWK gave no AUC gain locally (0.7673 vs 0.7675) — rejected.
State GDP/population/HDI joins add complexity and no isolated effect size — skipped.
Isotonic calibration can lower AUC (ties); full-precision probabilities kept.

Decision: final catalogue scores = mean of HistGB and LightGBM15 probabilities. The
browser-deployable logistic model is unchanged for fresh inputs. The public notebook
installs LightGBM if absent (free, no paid API).
