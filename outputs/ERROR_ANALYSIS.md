# Error analysis (generated from grouped OOF predictions, 2026-12-16)

Source: `outputs/metrics.json`. Validation: StratifiedGroupKFold(5) by `RescuerID`;
train and served shelters are disjoint (zero overlap).

## Aggregate

| Model | AUC | Log-loss | Brier | ECE |
| :--- | ---: | ---: | ---: | ---: |
| Heuristic (age + fee - photos) | 0.565 | 0.982 | 0.309 | 0.226 |
| Browser logistic | 0.616 | 0.673 | 0.240 | 0.015 |
| HistGradientBoosting | 0.687 | 0.638 | 0.223 | 0.016 |

Per-fold HistGB AUC: 0.670, 0.709, 0.693, 0.677, 0.687 (spread ~0.04).

## Slices

| Slice | n | AUC | ECE | Note |
| :--- | ---: | ---: | ---: | :--- |
| Dog | 8,132 | 0.693 | 0.025 | stronger |
| Cat | 6,861 | 0.671 | 0.015 | slightly weaker |
| Age 0–3 months | 7,952 | 0.633 | 0.027 | weakest large slice |
| Age 4–12 months | 4,259 | 0.662 | 0.016 | |
| Age 13+ months | 2,782 | 0.716 | 0.024 | strongest |
| Zero photos | 341 | 0.640 | 0.089 | overconfident; small slice |
| 3+ photos | 9,059 | 0.685 | 0.021 | |

## Honest limitations

- Historical adoption speed is used as a proxy for rehoming urgency; it is not a
  donation label and no such labels exist in the starter data.
- Young pets and pets without photos are the weak spots; zero-photo probabilities
  should be treated as low-confidence, but the demo still displays them with the
  ECE caveat in the Writeup.
- Fee distribution differs (train 0–3000, served 0–1500) — a documented shift.
- No rescuer-level features beyond the grouping ID are available in the training
  source, so the served "new shelter" setting cannot be personalised further.
