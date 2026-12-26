# SecondChance Match — funding the pets who would wait the longest

**Final.** No credentials in this Writeup or notebook.

## The problem

A "Donate Now" button asks for money before it gives the visitor anything of value.
PetFinder.my, shelters and individual rescuers need a lighter way to turn an everyday
pet-lover moment into steady funding. **SecondChance Match** gives the visitor something
first: an estimate of whether a rescue pet would otherwise wait 90+ days for a home,
three concrete suggestions to improve that pet's listing, and a one-tap simulated
micro-pledge that a simulated sponsor matches inside a declared daily pool. The model decides which pets
get featured and their match tier — the engine of the product, not a badge.

Static website: https://ykhattam.github.io/petfinder-secondchance-match/ .
Code: https://github.com/ykhattam/petfinder-secondchance-match .
Reproducible notebook: https://www.kaggle.com/code/yassineelkhattam/secondchance-match-rehoming-urgency-grouped-cv .
Demo video (<=3 min): https://youtu.be/u-qKm3QPcuw . An upload-ready ~1:42
recording and screenshots are in the public repo.

## Data and how it is used

The competition starter catalogue has 3,972 unlabelled pet profiles from the historical
PetFinder.my adoption data (`test/test.csv`, with `test_images/` and `test_metadata/`).
`AdoptionSpeed` exists only in the sample submission, so we use this file as the
**fresh-input catalogue** the demo serves. Five catalogue photos appear in the demo with
attribution to PetFinder.my as a limited demonstration subset, not for redistribution.

Supervised training uses the **official starter** `petfinder-adoption-prediction/train/train.csv`
(14,993 pets, 24 columns including `AdoptionSpeed`), which the competition bundle provides.
We verified it is byte-identical (SHA-256 `589f0edc…`) to the public historical dataset
`datuman/petfinder-adoption-tabular-only-tables`, so the earlier public-data results are
reproducible either way; the notebook prefers the official starter file and falls back to
the public copy. No `PetID` overlaps the served catalogue. The bundle also contains
sentiment/metadata sidecars and Pawpularity tables, which we examined but did not use;
they would add image-model complexity and cost without a measured gain here.

The target is **long-stay risk: `AdoptionSpeed == 4`**, meaning the pet was not adopted
within 90 days. This is exactly the decision the product needs — promote and fund the
animals most likely to be overlooked. It is *not* a donation label; no such labels exist,
and we do not claim otherwise.

Features: numeric codes supplied by the dataset (age, fee, photos, videos, breed, colour,
gender, maturity, coat, vaccination, sterilisation, health, state, quantity), text-derived
features from each description (length, word count and TF-IDF->truncated-SVD components
fitted **inside each training fold only**), missing-name/description indicators, and a
label-free, transductive **shelter-size count** computed from all `RescuerID` values without
using any target. We tested and rejected five alternatives: breed target encoding, rank averaging, a
sentiment lexicon, typed-token TF-IDF and shelter-count quantile bins (no gain or worse
AUC/ECE); numbers are in the notebook.

## Validation

The labelled data and the served catalogue share **zero `RescuerID`s**: we deploy to
entirely new shelters. A random split would be optimistic, so we use
`StratifiedGroupKFold(5)` grouped on `RescuerID` (5,595 training groups, largest 459) and
report out-of-fold results:

| Model | OOF AUC | Log-loss | Brier | ECE |
| :--- | ---: | ---: | ---: | ---: |
| Constant prevalence (0.280) | 0.500 | 0.593 | 0.202 | 0.000 |
| Heuristic (age + fee - photos) | 0.630 | 0.768 | 0.230 | 0.113 |
| Browser-deployable logistic model | 0.682 | 0.556 | 0.186 | 0.016 |
| HistGradientBoosting alone | 0.758 | 0.508 | 0.168 | 0.019 |
| LightGBM (15 leaves) alone | 0.758 | 0.511 | 0.169 | 0.032 |
| **Probability blend — shipped catalogue scores** | **0.761** | **0.506** | **0.167** | **0.021** |

The shipped scores are a **probability average** of the two boosting models: rank
averaging was tested and rejected because it destroys calibration. A **cluster bootstrap
over shelters** gives a 95% interval for OOF AUC — an interval, not a single headline
number: approximately **[0.738, 0.784]**. As an honesty check we also report the
deliberately leaky random-fold AUC: because it shares shelters across folds it scores
substantially higher (0.818) — we quote the grouped number, which is what an unseen
shelter actually experiences. PR-AUC for the blend is 0.545 against a 28% base rate.
Slice analysis
is reported, not hidden: dogs 0.756, cats 0.768, pets aged 0–3 months 0.748, 4–12 months
0.710 (weakest large slice), 13+ 0.726, zero-photo pets 0.689 (ECE 0.077, n=341), 3+
photos 0.768. Fee ranges differ (train 0–3000, served 0–1500) — a documented shift.
Seeds, hashes and versions are in the notebook.

## Product and user experience

The homepage shows all 3,972 scored pets, filterable by urgency and searchable by `PetID`.
Each card shows the calibrated long-stay risk and an illustrative care budget (expected days
× RM12/day dog or RM8/day cat), making the score a concrete funding ask. A "Pledge RM2" action starts a simulated
**pledged -> verified -> paid** state machine. A simulated sponsor adds RM1 per verified
action, but only from a **declared RM100 daily pool** with a **two-pledge per-device daily
cap**, one pledge per pet per device and a three-per-minute velocity limit. Real corporate
matching is verified before disbursement and paid in batches; the demo mirrors that shape
without moving money. Sponsor brands are invented and no real logos are used.
A synthetic stress test (`notebook/stress_test.py`) replays 1,000 honest visitors (~2%
conversion) plus 1,500 bot attempts. Caps block 98/100 single-device bursts, but 300
distributed Sybil devices drain the RM100 pool first, starving all 23 honest pledges. We
report this failure openly: production needs server-side identity, per-IP quotas and
proof-before-payout.

A **free listing coach** accepts a fresh, typed profile (no photo upload, no API call).
It runs the notebook's exact exported logistic coefficients in the browser and shows each
fix's **model what-if delta** (e.g. −3.5 pp for 3+ photos). Changing vaccination/sterilisation
labels alone raises predicted risk (+20.6 pp), so we report that honestly instead of
recommending it; deltas are associational, not causal
([Lampe & Witte 2015](https://www.tandfonline.com/doi/abs/10.1080/10888705.2014.982796),
[Picture Perfect Pups 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7022657/)).
The stronger HistGradientBoosting catalogue scores are cached — the rubric favours this.

A **premium Profile Builder** unlocks, for a simulated $2 donation, a share card with a
verified badge, multi-photo layout, view counter and basic analytics snippet — the
concrete features real pet platforms charge for ([PetRescue NZ](https://www.petrescue.org.nz/pricing/),
[Pets Home](https://www.petshome.app/en/pricing)). Nothing is actually charged. An impact
dashboard shows simulated funds unlocked, profiles improved, high-risk pets prioritised
and a simulated sponsor leaderboard. This also addresses the general awards: repeat daily
pledges, share cards and the leaderboard target Community Engagement; the optional Profile
Builder is a Premium Feature; the RM 0–2 cost targets Budget Deployment.

## Who pays and where the money goes

Real payers would be pet lovers making small pledges for a specific pet, pet owners paying
a few dollars for the Profile Builder, and sponsors funding per-verified-share matches.
The illustrative pledge split is **60% PetFinder.my, 30% the listing shelter, 10% the
individual rescuer**. Every payment, sponsor hook and payout here is **simulated**: no real
charge is made, no funds leave the demo, and no live PetFinder endpoint is queried. In
Malaysia, FPX charges a flat RM1.00–2.50 per transaction
([toyyibPay](https://malaysiapg.com.my/best/payment-gateway-duitnow-qr),
[HitPay](https://hitpayapp.com/my/pricing)), swallowing an RM2 pledge; DuitNow QR costs
0–1.5%, with 0% for NGOs ([TNG](https://www.tngdigital.com.my/assets/images/DuitNow_Merchant_Agreement.pdf))
or 0.25–0.35% ([RHB, via Fintech News Malaysia](https://fintechnews.my/61646/payments-remittance-malaysia/qr-charge-mof-duitnow-merchant-fees)),
so ~RM0–0.03 on RM2.

## Operating cost and margin

Static hosting is free-tier edge hosting; catalogue inference is cached and fresh-input
inference runs in the visitor's browser. There is no paid API, GPU server or per-call LLM
chain in the required path. Estimated monthly hosting plus inference **per 1,000 active
users is RM 0–2.00** (about US$0–0.50): static requests and browser compute are RM 0,
a tiny KV tier is RM 0–0.50, and an optional domain RM 0–1.50, consistent with
[Cloudflare Pages](https://pages.cloudflare.com/) and
[Workers](https://developers.cloudflare.com/workers/platform/pricing/) free tiers.

Funds are simulated, so we show a sensitivity table:
at 0.5%/1%/5% conversion of 1,000 users with RM1–2 pledges, simulated funds are roughly
RM5 / RM20 / RM100, giving cost-to-funds ratios of about 0.40 / 0.10 / 0.02. We do not
claim measured conversion or real donations.

## Limitations

- Long-stay risk is a proxy for which pet needs funding attention, not donation propensity.
- The middle age band (4–12 months) and zero-photo slice are weaker; zero-photo predictions
  have elevated calibration error.
- The shelter-size feature is transductive and label-free; a fresh typed profile uses an
  exported median default. Photo/profile associations are observational, not causal.
- Real payments, identity verification and payout rails would need to be built and audited
  before any money moved. The demo is deliberately simulated.

## Reproducibility and disclosure

The attached notebook uses the official starter training data (falling back to the
byte-identical public copy), runs grouped-CV validation and baselines, prints every metric
above and writes the JSON artifacts consumed by the demo. **AI-assisted development tools (OpenCode agents) were used to write and
review the code, notebook and writeup; all claims were verified by executing the notebook
and demo locally and on Kaggle**, as the host FAQ requires such tools to be disclosed.
Code is MIT; this writeup is CC BY 4.0. No API keys, passwords or private credentials appear
in the Writeup or attached notebook.
