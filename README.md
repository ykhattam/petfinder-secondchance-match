# PetFinder.my — AI Fur Good (Kaggle `petfinder-ai-fur-good`)

**Status:** Gate 0 PASS-with-owner-GO (2026-12-16). Rules accepted, data download in progress.
This project is the named owner of the Jan 21 – Apr 18 slot as of 2026-12-16
(`../../Q1_2027_TARGET_DECISION.md` addendum); GGA and other projects are paused, not deleted.

## Verified facts

| Fact | Value | Evidence |
| :--- | :--- | :--- |
| Deadline | 2027-02-28 23:59:59 UTC | Kaggle CLI + overview |
| Reward | $50,000 ($35k main + $15k category awards) | Kaggle CLI + rules |
| Leaderboard | None (human rubric judging) | overview |
| Submission | One Writeup <=1500 words + public notebook + live demo + media/video <=3 min | overview |
| Demo lifetime | Must stay online through judging (anticipated 2027-04-30) | overview |
| Starter data | Historical PetFinder adoption dataset: label CSVs, `test/`, `test_images/`, `test_metadata/`; >=20,000 files / >=423 MB | Kaggle CLI manifest |
| Winner license | MIT/Apache-2.0 code, CC BY 4.0 writeup; public after close | rules |

## Public artifacts

- Live demo: https://ykhattam.github.io/petfinder-secondchance-match/
- Code: https://github.com/ykhattam/petfinder-secondchance-match
- Kaggle notebook: https://www.kaggle.com/code/yassineelkhattam/secondchance-match-rehoming-urgency-grouped-cv
- Writeup draft: `writeup/WRITEUP.md` (1,216 words; only the YouTube placeholder remains)

## Objective

A working, purely digital fundraising system whose ML does real product work,
with near-zero inference and hosting cost. Target the $5,000 Budget Deployment
and/or Community Engagement awards first; main track is stretch.

## Hard constraints

- Never scrape or send automated requests to the live PetFinder.my site or its endpoints.
- No physical merchandise, warehousing or delivery logistics.
- No credentials in the Writeup or attached notebook; judge-only logins go in a
  separate private notebook linked (not attached) from the Writeup.
- Competition data: non-commercial / competition / academic use only.
- ML must not be bolted on: rubric score 1 is explicitly "bolted-on analytics".

## Layout

- `gate0/` — go/no-go evidence, one JSON per check, `verdict.md`.
- `docs/PRODUCT_CONCEPTS.md` — concept shortlist and rubric mapping.
- `DECISIONS.md` — decision log (ADRs).
- (planned) `notebook/` — public Kaggle analysis/ML notebook.
- (planned) `app/` — static demo + client-side model artifact.

## Next steps

1. Finish data download (`/mnt/data/tmp/opencode/petfinder_data`), inspect columns
   and image metadata; resolve B1 in `gate0/b1_leakage.json`.
2. Choose concept and freeze an ADR; define the public notebook's validation design.
3. Build a heuristic baseline first, then a small model; lock seeds and log hashes.
4. Ship a static demo with a hard spend cap and an explicit SLO; record cost math.
5. Produce the <=3 min demo video, media gallery and <=1500-word Writeup; self-audit
   against the published 0–4 anchors before submission.

## Not claimed

No score, rank, submission, model result or demonstrated funds raised. Funds and
payment/sponsor hooks in the demo are simulated and must be described as such.
