# Error analysis — executed public Kaggle notebook v5

Source: `outputs/metrics.json` (sklearn 1.6.1 on Kaggle). Target = long-stay risk
(`AdoptionSpeed == 4`). Validation: StratifiedGroupKFold(5) by `RescuerID`; training and
served shelters are disjoint (zero overlap).

## Aggregate

| Model | AUC | Log-loss | Brier | ECE |
| :--- | ---: | ---: | ---: | ---: |
| Constant prevalence (0.280) | 0.500 | 0.593 | 0.202 | 0.000 |
| Heuristic (age + fee - photos) | 0.630 | 0.768 | 0.230 | 0.113 |
| Browser logistic | 0.682 | 0.556 | 0.186 | 0.016 |
| HistGradientBoosting | 0.758 | 0.508 | 0.168 | 0.019 |

Per-fold HistGB AUC: 0.718, 0.757, 0.756, 0.773, 0.784. Cluster-bootstrap (500 resamples
of shelters) 95% CI for OOF AUC: [0.735, 0.781] — reported instead of a single headline.

## Slices

| Slice | n | AUC | ECE | Note |
| :--- | ---: | ---: | ---: | :--- |
| Dog | 8,132 | 0.754 | 0.023 | |
| Cat | 6,861 | 0.762 | 0.014 | slightly stronger |
| Age 0–3 months | 7,952 | 0.747 | 0.010 | |
| Age 4–12 months | 4,259 | 0.705 | 0.036 | weakest large slice |
| Age 13+ months | 2,782 | 0.720 | 0.046 | higher calibration error |
| Zero photos | 341 | 0.684 | 0.083 | small slice, elevated ECE |
| 3+ photos | 9,059 | 0.765 | 0.016 | |

## Experiments deliberately not shipped

- Breed1+Breed2 out-of-fold target encoding: no gain over the label-free shelter-size feature.
- Rank-averaged HistGB + ExtraTrees + logistic ensemble: worse AUC and ECE.
- Public sentiment lexicon: 0.695 vs 0.696 on the previous target — rejected.
- TF-IDF over description + typed profile tokens: 0.691 vs 0.696 — rejected.

## Honest limitations

- Long-stay risk is a proxy for funding attention, not donation propensity.
- The 4–12-month band and zero-photo slice are weakest; zero-photo ECE is 0.083.
- Fee distribution differs (train 0–3000, served 0–1500) — documented shift.
- Shelter-size count is transductive and label-free; fresh profiles use an exported default.
