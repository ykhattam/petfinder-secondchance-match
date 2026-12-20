# Error analysis — executed public Kaggle notebook v6 (blended model)

Source: `outputs/metrics.json` (sklearn 1.6.1, LightGBM on Kaggle). Target = long-stay
risk (`AdoptionSpeed == 4`). Validation: StratifiedGroupKFold(5) by `RescuerID`; training
and served shelters are disjoint (zero overlap).

## Aggregate

| Model | AUC | Log-loss | Brier | ECE |
| :--- | ---: | ---: | ---: | ---: |
| Constant prevalence (0.280) | 0.500 | 0.593 | 0.202 | 0.000 |
| Heuristic (age + fee - photos) | 0.630 | 0.768 | 0.230 | 0.113 |
| Browser logistic | 0.682 | 0.556 | 0.186 | 0.016 |
| HistGradientBoosting alone | 0.758 | 0.508 | 0.168 | 0.019 |
| LightGBM (15 leaves) alone | 0.758 | 0.511 | 0.169 | 0.032 |
| **Probability blend (shipped)** | **0.761** | **0.506** | **0.167** | **0.021** |

Cluster-bootstrap (500 shelter resamples) 95% CI for the blend's OOF AUC:
**[0.738, 0.784]**. PR-AUC of the blend is **0.545** against a 28.0% base rate.

Honesty check: a deliberately leaky random 5-fold CV (which shares shelters across
folds) scores **0.818** AUC versus **0.761** for the shelter-grouped folds. The quoted
number is the grouped one — it is what a new shelter actually experiences.

## Slices (blend)

| Slice | n | AUC | ECE | Note |
| :--- | ---: | ---: | ---: | :--- |
| Dog | 8,132 | 0.756 | 0.029 | |
| Cat | 6,861 | 0.768 | 0.014 | slightly stronger |
| Age 0–3 months | 7,952 | 0.748 | 0.016 | |
| Age 4–12 months | 4,259 | 0.710 | 0.026 | weakest large slice |
| Age 13+ months | 2,782 | 0.726 | 0.050 | higher calibration error |
| Zero photos | 341 | 0.689 | 0.077 | small slice, elevated ECE |
| 3+ photos | 9,059 | 0.768 | 0.019 | |

## Experiments deliberately not shipped

- Breed1+Breed2 out-of-fold target encoding: no gain over the label-free shelter-size feature.
- Rank-averaged blend: similar AUC but ECE 0.22 — probability averaging kept instead.
- Shelter-count quantile bins: 0.7673 vs 0.7675 locally — no gain.
- Public sentiment lexicon: 0.695 vs 0.696 on the previous target — rejected.
- TF-IDF over description + typed profile tokens: 0.691 vs 0.696 — rejected.
- Cat/dog specialist models: worse than a single model on both folds and aggregate.
- State GDP/population/HDI: no isolated effect size and join risk — skipped.

## Honest limitations

- Long-stay risk is a proxy for funding attention, not donation propensity.
- The 4–12-month band and zero-photo slice are weakest; zero-photo ECE is 0.077.
- Fee distribution differs (train 0–3000, served 0–1500) — documented shift.
- Shelter-size count is transductive and label-free; fresh profiles use an exported default.
- No isotonic/platt post-processing: monotone calibration cannot improve AUC and isotonic
  creates ties; full-precision probabilities are cached for the demo.
