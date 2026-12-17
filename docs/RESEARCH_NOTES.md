# External research notes — 2026-12-17 (public sources only)

Three parallel research streams were run: prior PetFinder competitions, analogous
Kaggle hackathon winners, and real-world fundraising products. Findings and decisions:

## Prior PetFinder competitions

- 2019 Adoption Prediction used quadratic weighted kappa; top solutions used
  **GroupKFold by RescuerID** because train/test rescuers were disjoint, and reported
  random CV ~0.479 vs grouped CV ~0.42 ([discussion](https://kaggle.com/competitions/petfinder-adoption-prediction/discussion/87331)).
  13th place: 10-fold GroupKFold, private QWK 0.44091; regression + fitted thresholds
  beat multiclass ([writeup](https://www.kaggle.com/competitions/petfinder-adoption-prediction/writeups/corochann-13-th-place-solution-summary-0-44091-65-)).
  1st place stacked NN + LGBM + XGB and rank-averaged before threshold fitting
  ([writeup](https://www.kaggle.com/competitions/petfinder-adoption-prediction/writeups/kaggler-ja-wodori-1st-place-solution-summary)).
- Reported useful features: TF-IDF→SVD on descriptions, RescuerID count/aggregates,
  image embeddings, breed target encoding (+0.007 in a 10th-place solution),
  state GDP/population ([10th place](https://github.com/chizhu/kaggle-petfinder-adoption-prediction-10th-solution)).
- Warnings: public LB and private LB barely correlated; public-fitted thresholds failed
  privately; the original 2019 winner was disqualified for scraping answers — never use
  live-site data ([DataRobot](https://www.datarobot.com/blog/the-problem-with-accuracy-kaggles-petfinder-dot-my-adoption-prediction-competition/)).
- 2021 Pawpularity: frozen embeddings + SVR, Swin/BEiT/ConvNeXt, TTA; metadata mostly
  useless; duplicate detection helped ([1st](https://www.kaggle.com/competitions/petfinder-pawpularity-score/writeups/giba-rapids-svr-magic-1st-place-winning-solution-p),
  [6th](https://www.kaggle.com/competitions/petfinder-pawpularity-score/writeups/chris-deotte-rapids-svr-6th-place-multitask-learni)).

**Decision:** adopt leakage-safe label-free shelter-size count; test then reject breed TE
and rank-averaging locally (see `outputs/ERROR_ANALYSIS.md`). No image model — we have no
downloaded training images and no free GPU path, and heavy CV would hurt the cost category.

## Hackathon winner patterns

- Video is the shortlist gate: app on screen within 10 s, problem + audience in 30 s,
  realistic data, no speed-up, public link checked logged out ([Devpost](https://info.devpost.com/blog/6-tips-for-making-a-hackathon-demo-video)).
- Writeup arc: problem → data → model → validation → product → money path → cost → limits;
  honest non-claims are rewarded ([SERENA](https://www.kaggle.com/competitions/gemma-4-good-hackathon/writeups/new-writeup-1777151346834),
  [Nyaya AI](https://www.kaggle.com/competitions/gemma-4-good-hackathon/writeups/nyaya-ai)).
- Cost is a mission argument, not an appendix; published free-tier numbers beat vague claims.
- Simulated payments must be labelled throughout, never blended with real ones.

**Decision:** `docs/VIDEO_SCRIPT.md` follows the 10 s / 30 s rule; Writeup follows the arc.

## Real-world fundraising products

- Roar Social replaces likes with penny micro-donations and ties a user score to real
  brand matching; arab.org / CLICKS●HELP cap one click/day/cause and publish proof
  ([Roar](https://roarsocial.com/press/roar-socials-gamified-giving-experience-now-available-exclusively-in-the-apple-app-store),
  [arab.org](https://arab.org/click-to-help/how-it-works/)).
- Corporate matching is verified then disbursed in batches, ratios ~1:1
  ([Double the Donation](https://doublethedonation.com/matching-gift-process)).
- Fraud signals used in charity platforms: pending-donation rate, IP fanout, velocity,
  honeypots, minimum amounts ([DonationGuard](https://www.wpcharitable.com/documentation/donationguard/)).
- Pet owners pay for visibility/proof: boosts, Spotlight, verified badge, analytics
  ([PetRescue NZ](https://www.petrescue.org.nz/pricing/), [Pets Home](https://www.petshome.app/en/pricing)).
- Photo/profile quality is **associated with** faster adoption, not proven causal
  ([Lampe & Witte](https://www.tandfonline.com/doi/abs/10.1080/10888705.2014.982796),
  [Picture Perfect Pups](https://pmc.ncbi.nlm.nih.gov/articles/PMC7022657/)).

**Decision:** added declared daily sponsor pool, per-device daily cap, pledged→verified→paid
state machine, listing coach with three concrete fixes and non-causal wording, impact
dashboard, and tangible premium features. All remain simulated and zero-cost.
