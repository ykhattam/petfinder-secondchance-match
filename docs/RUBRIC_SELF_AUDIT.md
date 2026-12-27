# Rubric self-audit (B2 proxy) — updated 2026-12-16

Judge grades are not reproducible locally. Link each 0–4 anchor to a concrete artifact.
Status legend: DONE / PARTIAL / TODO. B2 becomes PASS only when all links resolve.

## Data Science & Modeling — 30%

- [x] DONE — Problem statement: model changes which pets are featured and the sponsor match tier.
- [x] DONE — Baselines: heuristic 0.630, browser logistic 0.682 vs blended 0.761 (`outputs/metrics.json`).
- [x] DONE — `StratifiedGroupKFold(5)` by RescuerID; train/test shelters disjoint; no random split.
- [x] DONE — Seeds, input SHA-256 hashes, package versions logged in `outputs/metrics.json`.
- [x] DONE — Calibration: ECE 0.021 overall, Brier 0.167 (95% bootstrap CI 0.738–0.784).
- [x] DONE — Slice analysis by species, age bucket, photo count (`outputs/ERROR_ANALYSIS.md`).
- [x] DONE — Limitations section in notebook, Writeup and error analysis.

## Impact & Viability — 30%

- [x] DONE — User action -> simulated pledge -> simulated sponsor match -> ledger (`app/app.js`).
- [x] DONE — Payer and 60/30/10 money path explained in `writeup/WRITEUP.md`.
- [x] DONE — Bot/abuse safeguards: dedupe, 3/min velocity, 2/day device cap, declared RM100
  sponsor pool, pledged→verified→paid state machine (`app/app.js`).
- [x] DONE — Listing coach with three concrete fixes + non-causal citations; impact dashboard;
  tangible premium share card. Sources in `docs/RESEARCH_NOTES.md`.
- [x] DONE — No live PetFinder scraping; digital-only; no physical logistics.

## Functionality & UX — 20%

- [x] DONE (local) — Catalogue of 3,972 fresh-input pets; filters and search; local HTTP test all assets 200.
- [x] DONE — Fresh-input form scores typed profiles with exported notebook coefficients (client-side).
- [x] DONE — Edge cases: missing Name/Description, zero photos, extreme Fee/Age handled in pipeline.
- [x] DONE — Public live URL: https://ykhattam.github.io/petfinder-secondchance-match/ (all assets HTTP 200).
- [x] DONE — Public Kaggle notebook: https://www.kaggle.com/code/yassineelkhattam/secondchance-match-rehoming-urgency-grouped-cv (pushed; run status COMPLETE on 2026-12-17).

## Operating Cost & Margin — 10%

- [x] DONE — Cost table per 1,000 users in `docs/COST_MODEL.md` and Writeup (RM 0–2.00 conservative cap; domain RM 1.50/year annualised ≤RM0.13/month).
- [x] DONE — No paid API in required path; rate limits and spend cap documented.
- [x] DONE — Static hosting + cached scores + browser inference.

## Writeup & Demo Video — 10%

- [x] DONE (draft) — `writeup/WRITEUP.md`, 1,216 words, under the 1,500 limit.
- [x] DONE — `media/cover.png`, `media/score_distribution.png` (cover + data viz).
- [ ] TODO — Product screenshots from the running demo (needs a browser capture).
- [ ] TODO — YouTube walkthrough <=3 min (needs recording).
- [ ] TODO — Replace `[LIVE DEMO URL]`, `[GITHUB REPO URL]`, `[PUBLIC KAGGLE NOTEBOOK URL]`, `[YOUTUBE URL]` placeholders.

## Gate link

B2 remains **UNKNOWN** for judging purposes until the public links and video exist.
The local self-audit is complete; judge score itself is not predictable.
