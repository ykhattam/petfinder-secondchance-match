"""Quantified synthetic stress test for the demo's pledge safeguards.

Replicates the exact gate order and constants in app/app.js::pledge:
  1. velocity limit: 3 pledge attempts / 60 s per device
  2. dedupe: 1 pledge per pet per device (ever, in session)
  3. daily cap: 2 verified pledges / device / UTC day
  4. declared sponsor pool: RM 100 / day (RM 2 pledge + RM 1 match = RM 3)

All pledges and funds here are simulated. Pool debit is modeled at attempt time
(conservative reservation); app.js debits at payout 2.6 s later, so this avoids
transient over-commit under simultaneous bursts. Output: outputs/stress_test.json.
"""
import argparse
import json
import random
from collections import Counter
from pathlib import Path

DAILY_CAP = 2
POOL_PER_DAY = 100
PLEDGE = 2
MATCH = 1
RATE_MAX = 3
RATE_WINDOW_MS = 60_000
DAY_MS = 86_400_000


class Gate:
    def __init__(self, pet_ids):
        self.pet_ids = pet_ids
        self.pledges = {}      # device -> {pet_id: ts}
        self.stamps = {}       # device -> [ts]
        self.daily = {}        # device -> {day: count}
        self.pool = POOL_PER_DAY
        self.funds = 0
        self.match = 0
        self.blocks = Counter()
        self.paid = Counter()  # honest / bot

    def attempt(self, device, pet_id, ts, who):
        now = ts
        self.stamps[device] = [t for t in self.stamps.get(device, []) if now - t < RATE_WINDOW_MS]
        if len(self.stamps[device]) >= RATE_MAX:
            self.blocks[(who, "rate_limit")] += 1
            return False
        if pet_id in self.pledges.get(device, {}):
            self.blocks[(who, "dedupe")] += 1
            return False
        day = now // DAY_MS
        if self.daily.get(device, {}).get(day, 0) >= DAILY_CAP:
            self.blocks[(who, "daily_cap")] += 1
            return False
        if self.pool < PLEDGE + MATCH:
            self.blocks[(who, "pool_exhausted")] += 1
            return False
        self.pledges.setdefault(device, {})[pet_id] = now
        self.stamps.setdefault(device, []).append(now)
        d = self.daily.setdefault(device, Counter())
        d[day] += 1
        self.pool -= PLEDGE + MATCH
        self.funds += PLEDGE
        self.match += MATCH
        self.paid[who] += 1
        return True


def run(seed=42):
    rng = random.Random(seed)
    pet_ids = [f"p{i:04d}" for i in range(4000)]
    honest_users = 1000
    honest_sessions = []

    # Honest traffic: 1,000 visitors, ~2% convert to a pledge, 20% of those make
    # a second distinct pledge (matches the Writeup's 0.5%/1%/5% sensitivity band).
    for u in range(honest_users):
        if rng.random() >= 0.02:
            continue
        dev = f"honest-{u}"
        t0 = rng.randrange(0, DAY_MS - 120_000)
        n = 2 if rng.random() < 0.20 else 1
        for pet in rng.sample(pet_ids, n):
            honest_sessions.append((dev, pet, t0 + rng.randrange(0, 30_000), "honest"))

    bot_regimes = {
        "click_burst": [],       # one device, 100 rapid attempts across distinct pets
        "pet_farm": [],          # 50 devices, 20 attempts each in 10 s
        "device_rotation": [],   # 200 fresh devices, 1 attempt each in 10 s
        "low_and_slow": [],      # 50 devices, 4 attempts/day spread over 24 h
    }
    base = 1000  # all bot activity targets the same UTC day as honest traffic
    for k in range(100):
        bot_regimes["click_burst"].append(("bot-burst-1", pet_ids[k], base + k * 25, "bot"))
    for d in range(50):
        for k in range(20):
            bot_regimes["pet_farm"].append((f"bot-farm-{d}", pet_ids[(d * 20 + k) % 4000],
                                            base + 10_000 + k * 500, "bot"))
    for d in range(200):
        bot_regimes["device_rotation"].append((f"bot-rot-{d}", pet_ids[d], base + 20_000 + d * 50, "bot"))
    for d in range(50):
        for k in range(4):
            bot_regimes["low_and_slow"].append((f"bot-slow-{d}", pet_ids[(d * 4 + k) % 4000],
                                                base + k * 20_000_000, "bot"))

    def evaluate(include_bots):
        g = Gate(pet_ids)
        events = list(honest_sessions)
        if include_bots:
            for regime in bot_regimes.values():
                events += regime
        events.sort(key=lambda e: e[2])
        for dev, pet, ts, who in events:
            g.attempt(dev, pet, ts, who)
        return g

    clean = evaluate(False)
    mixed = evaluate(True)
    blocked_bot = sum(v for (who, _), v in mixed.blocks.items() if who == "bot")
    leaked_bot = mixed.paid["bot"]
    honest_blocked_clean = sum(v for (who, _), v in clean.blocks.items() if who == "honest")
    honest_blocked_mixed = sum(v for (who, _), v in mixed.blocks.items() if who == "honest")

    per_regime = {}
    for name, events in bot_regimes.items():
        g = Gate(pet_ids)
        for dev, pet, ts, who in sorted(events, key=lambda e: e[2]):
            g.attempt(dev, pet, ts, who)
        per_regime[name] = {
            "attempts": len(events),
            "blocked": sum(g.blocks.values()),
            "paid": g.paid["bot"],
            "leaked_rm": g.paid["bot"] * (PLEDGE + MATCH),
            "block_reasons": {k[1]: v for k, v in g.blocks.items()},
        }

    by_reason = lambda who: {k[1]: v for k, v in mixed.blocks.items() if k[0] == who}

    return {
        "scenario": ("1,000 honest visitors at ~2% pledge conversion, plus 1,500 synthetic bot "
                     "attempts arriving early in the same UTC day (worst-case pool griefing)."),
        "constants": {"daily_cap": DAILY_CAP, "pool_per_day": POOL_PER_DAY,
                      "pledge_rm": PLEDGE, "match_rm": MATCH,
                      "rate_max_per_min": RATE_MAX},
        "honest_sessions": len(honest_sessions),
        "honest_users": honest_users,
        "clean_baseline": {
            "honest_paid_pledges": clean.paid["honest"],
            "honest_blocked": honest_blocked_clean,
            "simulated_funds_rm": clean.funds,
            "pool_remaining_rm": clean.pool,
        },
        "under_attack": {
            "honest_paid_pledges": mixed.paid["honest"],
            "honest_blocked": honest_blocked_mixed,
            "bot_attempts": sum(len(v) for v in bot_regimes.values()),
            "bot_blocked": blocked_bot,
            "bot_paid_pledges": leaked_bot,
            "bot_leaked_rm": leaked_bot * (PLEDGE + MATCH),
            "simulated_funds_rm": mixed.funds,
            "pool_remaining_rm": mixed.pool,
            "block_reasons": {f"{k[0]}:{k[1]}": v for k, v in mixed.blocks.items()},
            "honest_blocks_by_reason": by_reason("honest"),
            "bot_blocks_by_reason": by_reason("bot"),
        },
        "per_regime": per_regime,
        "note": ("Synthetic stress test of the exact client-side safeguards in app/app.js. "
                 "Caps stop single-device bursts (98/100 blocked) but distributed Sybil devices "
                 "drain the declared RM100 daily pool before honest donors arrive. Production "
                 "therefore needs server-side identity, per-IP/account quotas, pool reservation "
                 "and proof-before-payout checks before disbursement; we do not claim the "
                 "browser-only demo solves Sybil abuse."),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("outputs/stress_test.json"))
    args = ap.parse_args()
    res = run()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2))
    print(json.dumps({k: res[k] for k in ("honest_sessions", "clean_baseline", "under_attack")}, indent=2))
