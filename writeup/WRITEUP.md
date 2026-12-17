# SecondChance Match — turning pet-profile moments into simulated sponsor funding

**Status: draft.** Only the YouTube URL placeholder remains. No credentials appear here or in the attached notebook.

## The problem

A "Donate Now" button asks for money before it gives the visitor anything of value.
PetFinder.my, shelters and individual rescuers need a lighter way to turn an everyday
pet-lover moment into steady funding. **SecondChance Match** gives the visitor something
first: a *rehoming urgency* estimate for a real rescue pet, three concrete suggestions
to improve that pet's listing, and a one-tap simulated micro-pledge that a simulated
sponsor matches inside a declared daily pool. The machine-learning model is the engine
of the product — it decides which pets get featured and what match tier is offered —
not a badge on it.

Static website: https://ykhattam.github.io/petfinder-secondchance-match/ .
Code: https://github.com/ykhattam/petfinder-secondchance-match .
Reproducible notebook: https://www.kaggle.com/code/yassineelkhattam/secondchance-match-rehoming-urgency-grouped-cv .
Demo video (<=3 min): [YOUTUBE URL — TODO before submission]. An upload-ready
1:41 recording with real interactions is in the public repo at
`media/demo_walkthrough.mp4` (screenshots in `media/screenshots/`).

## Data and how it is used

The competition starter catalogue has 3,972 unlabelled pet profiles from the historical
PetFinder.my adoption data (`test/test.csv`, with `test_images/` and `test_metadata/`).
`AdoptionSpeed` exists only in the sample submission, so we use this file as the
**fresh-input catalogue** the demo serves.

Supervised training uses a **public** Kaggle dataset,
`datuman/petfinder-adoption-tabular-only-tables/train.csv`: 14,993 pets, the same 24-column
schema plus `AdoptionSpeed`. It is free and equally available to all entrants and is
historical PetFinder data, which the rules permit. No `PetID` overlaps the catalogue.

`AdoptionSpeed` is ordinal (0 = adopted within 0 days, 4 = not adopted within 90 days).
We binarise it to **urgent = AdoptionSpeed >= 3**, a proxy for a pet that needs help being
rehomed. We deliberately do **not** claim it predicts donation propensity: no donation
labels exist, and inventing them would be dishonest.

Features: numeric codes supplied by the dataset (age, fee, photos, videos, breed, colour,
gender, maturity, coat, vaccination, sterilisation, health, state, quantity), text-derived
features from each description (length, word count and TF-IDF->truncated-SVD components
fitted **inside each training fold only**), missing-name/description indicators, and a
label-free, transductive **shelter-size count** computed from all `RescuerID` values without
using any target. Prior PetFinder winners found shelter-level aggregates useful; we tested
this explicitly. We also tested out-of-fold breed target encoding and a rank-averaged
GBDT/ExtraTrees ensemble and **did not ship them** because they added nothing or reduced
AUC in our grouped CV.

## Validation

The labelled data and the served catalogue share **zero `RescuerID`s**: we deploy to
entirely new shelters. A random split would be optimistic, so we use
`StratifiedGroupKFold(5)` grouped on `RescuerID` (5,595 training groups, largest 459) and
report out-of-fold results:

| Model | OOF AUC | Log-loss | Brier | ECE |
| :--- | ---: | ---: | ---: | ---: |
| Constant prevalence (0.497) | 0.500 | 0.693 | 0.250 | 0.000 |
| Heuristic (age + fee - photos) | 0.565 | 0.982 | 0.309 | 0.226 |
| Browser-deployable logistic model | 0.614 | 0.674 | 0.240 | 0.017 |
| HistGradientBoosting (catalogue scores) | **0.688** | **0.638** | **0.223** | **0.017** |

Adding the shelter-size feature raised the public grouped-CV AUC from 0.681 to 0.688. The model
clears both baselines and is well calibrated, so probabilities can drive match tiers
rather than just a ranking. Slice analysis is reported, not hidden: dogs 0.692, cats
0.673, pets aged 0–3 months 0.635 (weakest large slice), 4–12 months 0.668, 13+ 0.715,
zero-photo pets 0.676 (ECE 0.082, small slice n=341), 3+ photos 0.682. Fee ranges differ
(train 0–3000, served 0–1500) — a documented distribution shift. Seeds, input hashes and
package versions are in the notebook.

## Product and user experience

The homepage shows all 3,972 scored pets, filterable by urgency and searchable by `PetID`.
Each card shows the calibrated score; a "Pledge RM2" action starts a simulated
**pledged -> verified -> paid** state machine. A simulated sponsor adds RM1 per verified
action, but only from a **declared RM100 daily pool** and with a **two-pledge per-device
daily cap**, one pledge per pet per device and a three-per-minute velocity limit. Real
corporate matching is verified before disbursement and paid in batches; the demo mirrors
that shape without moving money.

A **free listing coach** accepts a fresh, typed profile (no photo upload, no API call).
It runs the notebook's exact exported logistic coefficients in the browser and suggests
three concrete fixes: at least three clear photos, an 80+ character description, and an
explicit Yes/No vaccination/sterilisation status. Photo quality and profile detail are
*associated with* faster adoption in published observational studies
([Lampe & Witte 2015](https://www.tandfonline.com/doi/abs/10.1080/10888705.2014.982796),
[Picture Perfect Pups 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7022657/)); we make
no causal claim. The stronger HistGradientBoosting scores for the catalogue are cached —
the rubric explicitly favours cached outputs.

A **premium Profile Builder** unlocks, for a simulated $2 donation, a share card with a
verified badge, multi-photo layout, view counter and basic analytics snippet — the
concrete features real pet platforms charge for ([PetRescue NZ](https://www.petrescue.org.nz/pricing/),
[Pets Home](https://www.petshome.app/en/pricing)). Nothing is actually charged.

An impact dashboard shows simulated funds unlocked, profiles improved, high-urgency pets
prioritised and a simulated sponsor leaderboard. Safeguards are visible on every screen.

## Who pays and where the money goes

Real payers would be pet lovers making small pledges for a specific pet, pet owners paying
a few dollars for the Profile Builder, and sponsors funding per-verified-share matches.
The illustrative pledge split is **60% PetFinder.my, 30% the listing shelter, 10% the
individual rescuer**. Every payment, sponsor hook and payout here is **simulated**: no
real charge is made, no funds leave the demo, and no live PetFinder endpoint is queried.
The banner, notebook and this Writeup all say so.

## Operating cost and margin

Static hosting is free-tier edge hosting; catalogue inference is cached and fresh-input
inference runs in the visitor's browser. There is no paid API, GPU server or per-call LLM
chain in the required path. Estimated monthly hosting plus inference **per 1,000 active
users is RM 0–2.00** (about US$0–0.50): static requests and browser compute are RM 0,
a tiny KV tier is RM 0–0.50, and an optional domain RM 0–1.50. This is consistent with
[Cloudflare Pages](https://pages.cloudflare.com/) and
[Workers](https://developers.cloudflare.com/workers/platform/pricing/) free tiers. Any
gated judge-only endpoint has a hard spend cap.

Because funds are simulated we show a sensitivity table rather than one headline number:
at 0.5%/1%/5% conversion of 1,000 users with RM1–2 pledges, simulated funds are roughly
RM5 / RM20 / RM100, giving cost-to-funds ratios of about 0.40 / 0.10 / 0.02. We do not
claim measured conversion or real donations.

## Limitations

- Adoption speed is a proxy for urgency, not donation propensity; it is trained on
  historical shelters and served on different ones.
- Young pets are the weakest large slice; zero-photo predictions have higher calibration
  error. The shelter-size feature is transductive and label-free; a fresh profile uses an
  exported median default.
- Photo/profile associations are observational, not causal.
- Real payments, identity verification and payout rails would need to be built and audited
  before any money moved. The demo is deliberately simulated.

## Reproducibility and license

The attached notebook downloads the public training data, runs the grouped-CV validation
and baselines, prints every metric above and writes the exact JSON artifacts consumed by
the static demo. Code is MIT; this writeup is CC BY 4.0. No API keys, passwords or private
credentials appear in the Writeup or attached notebook.
