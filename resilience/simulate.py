"""Research simulation only. Run: python -m resilience.simulate

Uses expected work (not a stochastic or timestamp-adversarial security model).
Hashpower changes by elapsed simulated time, even mid-block.
"""
import json
from resilience.targets import decode, encode, asert_next_bits, europa_legacy_next_bits

LIMIT = (1 << 236) - 1
BASE = 0x1e068e1c
SPACING = 300


def simulate(half_life=None, burst=65536, burst_seconds=180, horizon=7*86400):
    # Relative rate 1 means a mean interval of 300 seconds at BASE.
    # First hour steady, then burst, then return to original rate.
    changes = [(3600, burst), (3600+burst_seconds, 1)]
    now, rate, event = 0.0, 1, 0
    history = [(100, -600, BASE), (101, -300, BASE), (102, 0, BASE)]
    rows = []
    while now < horizon and len(rows) < 100000:
        h, stamp, bits = history[-1]
        next_bits = (europa_legacy_next_bits(parent_height=h, parent_bits=bits,
            parent_time=stamp, retarget_reference_time=history[-3][1],
            pow_limit=LIMIT) if half_life is None else asert_next_bits(
            anchor_bits=BASE, anchor_height=102, anchor_parent_time=-300,
            parent_height=h, parent_time=stamp, spacing=SPACING,
            half_life=half_life, pow_limit=LIMIT))
        required = SPACING * decode(BASE) / decode(next_bits)
        start = now
        while event < len(changes):
            boundary, new_rate = changes[event]
            capacity = max(0.0, boundary-now) * rate
            if required <= capacity:
                break
            required -= capacity
            now, rate = boundary, new_rate
            event += 1
        now += required / rate
        if now > horizon:
            return {"blocks": len(rows), "longest_completed_interval": max(
                (r["interval"] for r in rows), default=0),
                "unfinished_interval": horizon-start,
                "peak_relative_difficulty": max((r["relative_difficulty"] for r in rows), default=1),
                "stop": "horizon_with_pending_block", "half_life": half_life}
        history.append((h+1, int(now), next_bits))
        rows.append({"interval": now-start, "relative_difficulty": decode(BASE)/decode(next_bits)})
    return {"blocks": len(rows), "longest_completed_interval": max(
        (r["interval"] for r in rows), default=0), "unfinished_interval": 0,
        "peak_relative_difficulty": max((r["relative_difficulty"] for r in rows), default=1),
        "stop": "block_cap" if len(rows) == 100000 else "horizon", "half_life": half_life}


if __name__ == "__main__":
    print(json.dumps({"model": "expected-work; no stochastic or adversarial timestamp guarantees",
        "results": [simulate(h) for h in (None, 600, 1800, 3600, 21600, 172800)]}, indent=2))
