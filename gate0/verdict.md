# Gate 0 verdict — HOLD / owner decision required (not GO, not STOP-on-merit)

Started 2026-12-16 (UTC). Competition: Kaggle `petfinder-ai-fur-good`, deadline
2027-02-28 23:59:59 UTC, reward 50,000 USD (`evidence/cli_2026-12-16.txt`).
Every fact below has a command and a snapshot in `gate0/evidence/`. No domain
code, no paid compute, no rule acceptance, no team, no submission.

| Check | Verdict | One-line basis |
| :--- | :--- | :--- |
| Track A (kill-switch) | **PROCEED** | Zero spend, zero reservation, no rules accepted; stopping today costs nothing. |
| B1 leakage / data | **UNKNOWN** | Data content gated: `userHasEntered=False`; manifest shows only the historical adoption dataset (tabular + images), no donation table. |
| B2 evaluator parity | **UNKNOWN** | No machine evaluator exists (no leaderboards); human rubric judgment cannot be reproduced locally, only self-audited. |
| B3 output spec | **PASS** | Writeup <=1500 words + notebook + live demo + media/video; format and eligibility fully published. |
| B4 scoring | **PASS** | Weights 30/30/20/10/10, exact grade/4 x weight rule and 0-4 anchors published; video pre-screen is a binary gate. |
| B5 submission/cadence | **PASS** | One editable writeup per team until 2027-02-28; no leaderboard split; merger deadline unpublished (caveat). |
| B6 latency / SLO | **UNKNOWN** | No runtime ceiling; demo must work on fresh inputs and stay online to ~2027-04-30; no SLO published. |
| B7 benchmark->top gap | **UNKNOWN** | No leaderboard, benchmark or score exists; success is rubric-absolute, but there is no feedback loop. |
| B8 reward reality | **PASS** | CLI confirms 50,000 USD live; rules publish $35k main + $15k category awards; no pause/reactivation condition. |

## Gate rule applied

Gate 0 requires Track A = PROCEED/PIVOT **and** B1–B8 all PASS **and** B8 PASS
for a prize-eligible path. Result: Track A and B8 PASS, but B1/B2/B6/B7 are
UNKNOWN. UNKNOWN is not PASS. Therefore **this is not a certified prize-eligible
GO**. Per the skill, downgrade to learning-only and obtain an explicit owner
decision before Phase 1.

The decisive anti-honeypot check does **not** fire: there is no live leaderboard
and no paused reward, so this is the opposite of the Synth case
(`datacrunch-synth-rnd/gate0/verdict.md` B8 FAIL). On merit alone the prize is
real and worth pursuing; the hold is caused by unresolved evidence and a slot
collision, not by a fake reward.

## Slot collision — the real constraint

`Q1_2027_TARGET_DECISION.md:21` names **GGA (`garc-agent-harness` /
`generalist-gaming-agent`)** as the single owner of the Jan 21 – Apr 18 slot.
CLI confirms GGA is entered, ranked 308, and closes 2027-03-01 — one day *after*
PetFinder's 2027-02-28 deadline. Two full writeups, notebooks and demos would
land inside ~48 hours. No document reassigns the slot to PetFinder.

**If the decision is STOP, the named owner of the freed slot remains GGA / `garc-agent-harness`
(Kaggle `generalist-gaming-agent`, deadline 2027-03-01, $50,000), already recorded in
writing in `Q1_2027_TARGET_DECISION.md` and `INDEX.md`.** No calendar slot is left
unnamed; no low-value tinkering fills it.

## Two owner decisions required before Phase 1

1. **Rule acceptance.** Accepting the Kaggle rules is a binding legal agreement
   and is the only way to move B1 from UNKNOWN to PASS (inspect columns, define
   the ML target, confirm the validation split). I have not accepted it and will
   not accept it on the owner's behalf. Rule acceptance also triggers the data
   non-commercial-use restriction and the no-live-site-scraping prohibition.
2. **Slot classification.** Either (a) keep GGA as Q1 slot owner and authorize
   PetFinder as a *parallel near-term* target alongside CASMI/NFL, explicitly
   accepting the Feb 28 / Mar 1 deadline collision; or (b) STOP PetFinder and
   leave GGA as sole owner; or (c) explicitly reassign the Q1 slot, which requires
   a new owner decision, not just data access. Recommendation: **(b) unless there
   is clear spare capacity** — GGA is already entered and ranked, and PetFinder
   additionally demands a live demo, a 3-minute video and a media gallery on top
   of the ML work. If pursuing, aim at the $5,000 Budget Deployment or Community
   Engagement award with a near-zero-cost build rather than the main track.

## What is already settled if a GO is given

- Cost path: classical ML + static/edge hosting + client-side inference, with a
  hard spend cap — directly targets the Budget Deployment Award and the 10%
  Operating Cost category.
- Real work requirement: the public notebook must show sound validation,
  baselines and error analysis (30% DS); the starter data is adoption data, so
  the ML task must be designed to do genuine work for the fundraising product
  rather than being bolted on (rubric score 1 = "bolted-on analytics").
- Money path: only simulated payment/sponsor hooks are required and the Writeup
  must state who pays, how funds reach PetFinder.my/shelters/rescuers, and cost
  per 1,000 users vs funds raised. No real payment integration is needed.
- Anti-abuse: Community Engagement Award explicitly rewards bot/abuse filtering;
  existing rate-limit and telemetry components are reusable.
- Secret hygiene: no credentials in the Writeup or attached notebook; judge-only
  login details go in a separate private notebook linked (not attached).

## Owner decision — 2026-12-16: GO (overrides the HOLD above)

Owner instruction, verbatim: *"Start it completely and do not worry about the other projects"*
and, on rule acceptance: *"Yes — accept and inspect data"*.

- PetFinder.my - AI Fur Good becomes the **active target**. Other projects
  (including GGA) are paused, not deleted; GGA remains entered with rank 308.
- This is a **reassignment** of the Q1 slot by explicit owner decision, recorded
  in `Q1_2027_TARGET_DECISION.md` (2026-12-16 addendum).
- Rule acceptance is authorized; B1 may now be resolved by inspecting the data.
- Track A PROCEED + B8 PASS + explicit owner GO = prize-eligible path authorized.
  Remaining UNKNOWNs (B1/B2/B6/B7) are now work items for Phase 0/1, not blockers.

## Manifest addendum (2026-12-16, background pagination)

Command: paginated `kaggle competitions files petfinder-ai-fur-good --page-size 200 --format csv`
for up to 100 pages. Output: `pages 100 files 20000`, categories
`test_images 14465`, `test_metadata 5524`, `test 2`, nine label CSVs;
`total_bytes 423072102`. The 100-page cap was hit, so the manifest is larger
than 20,000 files. The starter data is the historical adoption dataset
(images + metadata), not a donation dataset — confirming B1's design constraint:
the ML task must be engineered for the fundraising product.

## Not claimed

No competition score, rank, model result, or submission exists. No Phase 1
model work was started at Gate 0. Rules acceptance and data download happen
only after this recorded owner GO.

## Phase 0/1 progress after GO (2026-12-16)

- B1 resolved to PASS: permitted public labelled source found (14,993 rows, same
  schema), zero PetID overlap, zero RescuerID overlap -> grouped CV mandatory.
- Model validated: StratifiedGroupKFold(5) by RescuerID, OOF AUC 0.761 vs 0.630
  heuristic / 0.682 browser logistic, ECE 0.021; slice analysis in
  `outputs/ERROR_ANALYSIS.md`. All metrics in `outputs/metrics.json`.
- Artifacts built: `notebook/petfinder_urgency.ipynb` (generated from the validated
  `notebook/pipeline.py`), `app/` static demo (cached scores + client-side logistic
  for fresh inputs), `writeup/WRITEUP.md` (1,486 words after falsification pass), `media/cover.png`.
- Local HTTP smoke test: `/`, `/app.js`, both JSON data files and an image all
  returned HTTP 200. No paid API, no GPU and no cloud spend used.
- Local git repository committed (827b430); nothing published remotely yet.

Public artifacts now live (2026-12-16):

- Repo: https://github.com/ykhattam/petfinder-secondchance-match (public, local commit 827b430).
- Demo: https://ykhattam.github.io/petfinder-secondchance-match/ (Pages from `gh-pages`
  branch root; `/`, `app.js`, both JSON data files and an image returned HTTP 200).
- Notebook: https://www.kaggle.com/code/yassineelkhattam/secondchance-match-rehoming-urgency-grouped-cv
  (pushed via `kaggle kernels push`; version 8 status **COMPLETE** (official starter data, PR-AUC + leaky-fold honesty check; core metrics unchanged), end-to-end run
  reproduced OOF AUC 0.7609 / 0.6823 / 0.6304 and ECE 0.0215).

**SUBMITTED 2026-12-26 (Main Track, 7/7 checklist complete).** Kaggle Writeup:
`https://www.kaggle.com/competitions/petfinder-ai-fur-good/writeups/new-writeup-1798274896233`
(final falsification-pass word count: 1,486 by `wc -w`, under the 1,500 limit).
Notebook v8 **COMPLETE** attached; unlisted 101.5 s walkthrough
(https://youtu.be/iapgxYkNzNg, loudness-normalised -17.5 LUFS) embedded plus cover +
8 gallery items; live demo,
GitHub repo and notebook added as Project Links.

Remaining obligations through judging (~2027-04-30): keep the GitHub Pages demo,
public Kaggle notebook and unlisted YouTube video online. Writeup remains retractable,
editable and resubmittable until 2027-02-28 23:59 UTC. B6 has a public host but no
measured long-run uptime SLO yet (GitHub Pages is free with no spend-cap risk).
