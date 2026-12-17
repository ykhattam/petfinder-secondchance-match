# Error analysis (generated from grouped OOF predictions, 2026-12-16)

Source: `outputs/metrics.json`. Validation: StratifiedGroupKFold(5) by `RescuerID`;
train and served shelters are disjoint (zero overlap).

## Aggregate

| Model | AUC | Log-loss | Brier | ECE |
| :--- | ---: | ---: | ---: | ---: |
| Heuristic (age + fee - photos) | 0.565 | 0.982 | 0.309 | 0.226 |
| Browser logistic | 0.614 | 0.673 | 0.240 | 0.014 |
| HistGradientBoosting | 0.681 | 0.641 | 0.225 | 0.020 |

Per-fold HistGB AUC: 0.693, 0.669, 0.670, 0.681, 0.694 (spread ~0.025).

## Slices

| Slice | n | AUC | ECE | Note |
| :--- | ---: | ---: | ---: | :--- |
| Dog | 8,132 | 0.689 | 0.026 | stronger |
| Cat | 6,861 | 0.663 | 0.018 | slightly weaker |
| Age 0–3 months | 7,952 | 0.622 | 0.030 | weakest large slice |
| Age 4–12 months | 4,259 | 0.664 | 0.018 | |
| Age 13+ months | 2,782 | 0.713 | 0.021 | strongest |
| Zero photos | 341 | 0.676 | 0.058 | higher calibration error; small slice |
| 3+ photos | 9,059 | 0.676 | 0.022 | |

## Honest limitations

- Historical adoption speed is used as a proxy for rehoming urgency; it is not a
  donation label and no such labels exist in the starter data.
- Young pets are the weakest large slice; the zero-photo slice has elevated
  calibration error (ECE 0.058) and should be treated as lower confidence.
- Fee distribution differs (train 0–3000, served 0–1500) — a documented shift.
- No rescuer-level features beyond the grouping ID are available in the training
  source, so the served "new shelter" setting cannot be personalised further.

All figures above are from the executed public Kaggle notebook (sklearn 1.6.1).
