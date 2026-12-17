# SecondChance Match — turning pet-profile moments into simulated sponsor funding

**Status: draft.** Placeholders in `[BRACKETS]` must be replaced with live URLs before submission.
Word count target: <=1,500. No credentials appear here or in the attached notebook.

## The problem

A "Donate Now" button asks for money before it gives the visitor anything of value.
PetFinder.my, shelters and individual rescuers need a lighter way to turn an everyday
pet-lover moment into steady funding. Our product, **SecondChance Match**, gives the
visitor something first: a *rehoming urgency* estimate for a real rescue pet, a reason
to care about that specific animal, and a one-tap simulated micro-pledge that a
simulated sponsor matches. The machine-learning model is the engine of the product,
not a badge on it — it decides which pets get featured and what match tier is offered.

The system is a static website: https://ykhattam.github.io/petfinder-secondchance-match/ .
Code: https://github.com/ykhattam/petfinder-secondchance-match .
Reproducible analysis: https://www.kaggle.com/code/yassineelkhattam/secondchance-match-rehoming-urgency-grouped-cv .
Demo video (<=3 min): [YOUTUBE URL — TODO before submission].

## Data and how it is used

The competition starter catalogue contains 3,972 unlabelled pet profiles from the
historical PetFinder.my adoption data (`test/test.csv`, plus `test_images/` and
`test_metadata/`). It has no `AdoptionSpeed` labels — that column exists only in the
sample submission. We therefore use it as the **fresh-input catalogue** the demo serves.

For supervised training we use a **public** Kaggle dataset,
`datuman/petfinder-adoption-tabular-only-tables/train.csv` (14,993 pets, 24 columns,
same schema plus `AdoptionSpeed`). It is free and equally available to all entrants,
and it is historical PetFinder data, which the rules permit. We verified that no
`PetID` overlaps the competition catalogue (zero direct leakage).

`AdoptionSpeed` is an ordinal outcome (0 = adopted within 0 days, 4 = not adopted
within 90 days). We binarise it to **urgent = AdoptionSpeed >= 3**, a proxy for a pet
that needs help being rehomed. The target is deliberately *not* "will this person
donate": no donation labels exist, and pretending otherwise would be dishonest.

Features: the numeric codes supplied by the dataset (age, fee, photos, videos, breed,
colour, gender, maturity, coat, vaccination, sterilisation, health, state, quantity),
plus simple text-derived features from each pet's description (length, word count) and
TF-IDF → truncated SVD components fitted **inside each training fold only**. Missing
names and descriptions get explicit indicators.

## Validation

The crucial property is that the labelled data and the served catalogue share **zero
`RescuerID`s**: we are deploying to entirely new shelters. A random split would
therefore be optimistic. We use `StratifiedGroupKFold(5)` grouped on `RescuerID`
(5,595 training groups; largest group 459 pets) and report out-of-fold results:

| Model | OOF AUC | Log-loss | Brier | ECE |
| :--- | ---: | ---: | ---: | ---: |
| Constant prevalence (0.497) | 0.500 | 0.693 | 0.250 | 0.000 |
| Heuristic (age + fee - photos) | 0.565 | 0.982 | 0.309 | 0.226 |
| Logistic regression (browser-deployable) | 0.614 | 0.673 | 0.240 | 0.014 |
| HistGradientBoosting (catalogue scores) | **0.681** | **0.641** | **0.225** | **0.020** |

Per-fold HistGradientBoosting AUC ranges 0.669–0.694. The model clears both baselines
by a wide margin and is well calibrated (ECE 0.020), so its probabilities can be used
as match tiers rather than just a ranking.

Slice error analysis is reported rather than hidden: AUC is 0.689 for dogs, 0.663 for
cats, **0.622 for pets aged 0–3 months**, 0.664 for 4–12 months, 0.713 for 13+, and
**0.676 for pets with zero photos** (ECE 0.058 — higher calibration error on a small slice,
n=341). Fee ranges also differ between train (0–3000) and served data (0–1500), a
documented distribution shift. Seeds, input hashes, package versions and fold sizes
are recorded in the notebook.

## Product and user experience

The homepage shows the 3,972 scored pets, filterable by urgency tier and searchable by
`PetID`. Each card shows the calibrated score and a "Pledge RM2" action. A verified
action increments a simulated ledger and triggers a simulated sponsor match of RM1.
A separate form accepts a **fresh, user-typed profile**: the exact logistic model
trained in the notebook is exported as coefficients and runs entirely in the browser
with no API call, so judges can test new inputs and see a real model inference. The
stronger HistGradientBoosting scores for the catalogue are precomputed and cached —
the rubric explicitly favours cached outputs.

A premium layer ("Profile Builder") unlocks an adoption-page HTML snippet in exchange
for a simulated $2 donation, addressing the Premium Feature award.

**Safeguards simulated in the demo:** one pledge per pet per device, a three-pledges-
per-minute rate limit, a device token, and a dedupe check. The Writeup and demo label
all of these as simulated — this is not a real identity or payment system. In a
production deployment the same logic would sit server-side with a payment provider;
none of that is required to test the demo.

## Who pays and where the money goes

In the real product the payers would be (a) pet lovers making a small pledge for a
specific pet, (b) pet owners paying a few dollars for the Profile Builder, and (c)
sponsors funding per-verified-share matches. The illustrative split of each pledge is
**60% to PetFinder.my, 30% to the listing shelter, 10% to the individual rescuer**.
In this submission every payment, sponsor hook and payout is **simulated**: no real
charge is made, no funds leave the demo, and no live PetFinder endpoint is queried.
This is stated in the banner, in the notebook and here.

## Operating cost and margin

Hosting is static (free edge tier); inference for catalogue pets is cached, and fresh
input inference runs in the visitor's browser. There is no paid API in the required
path, no GPU server and no per-call LLM chain. Estimated monthly hosting plus
inference **per 1,000 active users is RM 0–1.50 (about US$0–0.35)**, dominated by an
optional domain and a tiny KV tier; inference itself is RM 0. Rate limits and a hard
spend cap protect any gated judge-only endpoint.

Because donations are simulated we show a sensitivity table instead of a single
claim: at 0.5%/1%/5% conversion of 1,000 users pledges of RM1–2 produce roughly RM5,
RM20 and RM100 of simulated funds, giving cost-to-funds ratios of about 0.30, 0.075
and 0.015. The point is the *shape* of the economics: near-zero marginal cost means
even a small conversion rate clears the hosting bill. We do not claim measured
conversion or real donations.

## Limitations

- Adoption speed is a proxy for urgency, not a donation predictor; it is trained on
  historical shelters and served on different ones.
- Young pets are the weakest large slice (AUC 0.622); the zero-photo slice has
  elevated calibration error (ECE 0.058).
- The external training dataset is a public historical dataset with no rescuer
  analytics beyond `RescuerID`; a richer live feed would need a separate agreement.
- The demo is deliberately simulated: real payments, identity verification and
  payout rails would need to be built and audited before any money moved.
- Video and media gallery are submission artifacts, not model evidence; the model
  evidence is the attached notebook.

## Reproducibility and license

The attached notebook downloads the public training data, runs the grouped-CV
validation, prints every metric above, and writes the exact JSON artifacts consumed
by the static demo. Code is MIT licensed; this writeup is CC BY 4.0. No API keys,
passwords or private credentials appear in the writeup or the attached notebook.
