# Cost model — per 1,000 active users (template, pre-implementation)

Required by the Writeup: "estimated monthly hosting plus inference cost per 1,000
active users relative to expected funds raised". All numbers below are plan
assumptions, not measurements. Replace with observed figures before submission.

## Architecture that keeps the denominator small

- Static front end on free-tier edge hosting (Cloudflare Pages or GitHub Pages).
- Model runs client-side (ONNX/WebGPU) or scores are precomputed offline for the
  fixed sample catalogue; no server-side GPU and no paid LLM in the required path.
- Ledger is local/simulated (client-side state or a tiny free KV tier); simulated
  sponsor and payment hooks only, with an explicit "demo / no real charge" label.
- Hard spend cap and rate limits on any gated judge-only endpoint; no public API key.

## Cost table (to be verified)

| Item | Per month | Per 1,000 active users | Basis |
| :--- | ---: | ---: | :--- |
| Static hosting | $0 | $0 | free tier, <10k requests |
| Inference | $0 | $0 | browser ONNX / cached scores |
| Ledger/KV (if any) | $0–0.50 | $0–0.50 | free tier until cap |
| Domain (optional) | $0–1 | $0–1 | annualised |
| **Total** | **$0–1.50** | **$0–1.50** | order of magnitude: <$2 |

## Expected funds (simulated, illustrative)

The demo raises no real money. To make the comparison honest, show a sensitivity
table with explicit conversion assumptions rather than a single headline number:

| Conversion of 1,000 users | Pledge | Simulated funds | Cost : funds |
| ---: | ---: | ---: | ---: |
| 0.5% | $1 | $5 | <=0.30 |
| 1% | $2 | $20 | <=0.075 |
| 5% | $2 | $100 | <=0.015 |

Rules for the final Writeup:
- Say plainly that funds and sponsor/payment hooks are simulated.
- Name who pays in the real product (pet lovers / pet owners for a $2 premium
  tool / sponsors for per-share matching) and how money would reach PetFinder.my,
  shelters or individual rescuers.
- Do not claim measured conversion or real donations.
- If any paid API is used outside the demo path, state its cost and cap it.
