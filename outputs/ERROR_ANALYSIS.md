# Error analysis (generated from grouped OOF predictions)

Source: `outputs/metrics.json` from the executed public Kaggle notebook.
Validation: StratifiedGroupKFold(5) by `RescuerID`; train and served shelters are
disjoint (zero overlap). Figures are environment-specific (sklearn 1.6.1 on Kaggle).

## Aggregate

| Model | AUC | Log-loss | Brier | ECE |
| :--- | ---: | ---: | ---: | ---: |
| Heuristic (age + fee - photos) | 0.565 | 0.982 | 0.309 | 0.226 |
| Browser logistic | 0.614 | 0.674 | 0.240 | 0.017 |
| HistGradientBoosting | 0.688 | 0.638 | 0.223 | 0.017 |

Per-fold HistGB AUC: 0.693, 0.671, 0.678, 0.692, 0.705 (spread ~0.034).

## Slices

| Slice | n | AUC | ECE | Note |
| :--- | ---: | ---: | ---: | :--- |
| Dog | 8,132 | 0.692 | 0.028 | stronger |
| Cat | 6,861 | 0.673 | 0.016 | slightly weaker |
| Age 0–3 months | 7,952 | 0.635 | 0.023 | weakest large slice |
| Age 4–12 months | 4,259 | 0.668 | 0.019 | |
| Age 13+ months | 2,782 | 0.715 | 0.020 | strongest |
| Zero photos | 341 | 0.676 | 0.082 | higher calibration error; small slice |
| 3+ photos | 9,059 | 0.682 | 0.020 | |

## Experiments deliberately not shipped

- Out-of-fold breed1+breed2 target encoding (smoothing 20): no AUC change on top of the
  shelter-size feature; added complexity without gain.
- Rank-averaged HistGB + ExtraTrees + logistic ensemble: OOF AUC 0.689 versus 0.696 locally for
  the single HistGB, and worse ECE. Rejected.
- The label-free, transductive shelter-size count was the one change that helped
  (0.681 -> 0.688 in the public notebook) and is kept.

## Honest limitations

- Historical adoption speed is a proxy for rehoming urgency, not a donation label.
- Young pets are the weakest large slice; the zero-photo slice has elevated calibration
  error (ECE 0.082) and should be treated as lower confidence.
- Fee distribution differs (train 0–3000, served 0–1500) — a documented shift.
- Shelter-size count uses train+test IDs without labels; a fresh typed profile uses an
  exported median default.
