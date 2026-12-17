# Product concepts — shortlist (pre-data, 2026-12-16)

All concepts use only the permitted starter data / historical PetFinder datasets
and simulated money flows. "ML does real work" means the model output changes a
user-visible decision (which pet is featured, what match is offered, what a user
is asked to improve), not just a decorative score.

## Concept 1 — SecondChance Match (primary recommendation)

A shareable microsite: pick a pet from the provided catalogue (or upload a photo),
see an ML estimate of rehoming urgency/appeal, and a simulated sponsor pledges a
per-verified-share micro-donation. Each verified action increments a ledger routed
to a simulated PetFinder.my / shelter / rescuer payout.

- **ML:** tabular + image model predicting adoption speed (proxy for time in care);
  calibrated probability drives featured-pet ranking and the sponsor match tier.
- **Validation:** GroupKFold by pet ID; heuristic baseline (Fee, Age, PhotoAmt,
  breed) vs small GBM; image model vs baseline; ECE + slice error analysis by
  species, age, state. Out-of-fold only.
- **Cost:** precomputed scores for catalogue pets and/or browser ONNX; static
  hosting; $0 inference per 1,000 users.
- **Awards:** Budget Deployment (near-zero cost) + Community Engagement
  (rate-limit, dedupe and bot/abuse filter on pledge events).
- **Risk:** starter data has adoption labels, not donation labels. The Writeup must
  state plainly that urgency/appeal is predicted and donation amounts are simulated.

## Concept 2 — Profile Polish (premium add-on)

Upload a photo and profile text; get an appeal/photo-quality score and concrete
improvement suggestions. Free score; a $2 donation unlocks an "adoption page
builder" export.

- **ML:** photo appeal regressor + profile-completeness rules; same calibrated
  score family as Concept 1, so one notebook trains both outputs.
- **Awards:** Premium Feature ($5k) + Budget Deployment.
- **Risk:** "willingly pay" claim needs honest framing — simulated checkout, no
  real payment processor in the demo.

## Concept 3 — Shelter Funding Forecast (deprioritised)

Forecast monthly shelter funds from engagement signals; dashboard for rescuers.

- **Risk:** no donation data in the starter set; labels would be synthetic, which
  weakens the Data Science & Modeling category (30%). Only revisit if external
  public donation data is found and rules-compliant.

## Recommendation

Build Concept 1 as the core product and Concept 2 as its premium layer, sharing
one trained model and one public notebook. This concentrates effort on the 60%
of the rubric (Data Science + Impact), keeps inference off paid APIs, and makes
both the Budget Deployment and Premium Feature awards reachable with the same code.
