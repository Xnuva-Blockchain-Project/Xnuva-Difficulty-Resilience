"""B02: seeded offline liveness measurements using unchanged legacy targets.

An exponential work budget is consumed across elapsed-time hash-rate changes.
No actual mining, network traffic, timestamp validity or adversarial chain
selection is simulated. Rates are relative to a 300s mean interval at BASE.
"""
from dataclasses import dataclass
import json
import math
import random
from resilience.targets import decode, europa_legacy_next_bits

BASE = 0x1e068e1c
LIMIT = (1 << 236) - 1
DAY = 86400

@dataclass(frozen=True)
class Result:
    blocks: int
    max_completed_gap: float
    pending_gap: float
    peak_required_difficulty: float
    stop: str

def run(events, horizon, seed, max_blocks=100000):
    if (not math.isfinite(horizon) or horizon <= 0 or max_blocks < 1 or
        not events or events[0][0] != 0 or
        any(not math.isfinite(t) or not math.isfinite(rate) or
            t < 0 or rate < 0 for t, rate in events) or
        any(a[0] >= b[0] for a, b in zip(events, events[1:]))):
        raise ValueError("invalid scenario")
    rng = random.Random(seed)
    history = [(100,-600,BASE),(101,-300,BASE),(102,0,BASE)]
    now = 0.0
    idx = count = 0
    longest = 0.0
    peak = 1.0
    while now < horizon and count < max_blocks:
        start = now
        h, stamp, bits = history[-1]
        bits = europa_legacy_next_bits(parent_height=h,parent_bits=bits,
            parent_time=stamp,retarget_reference_time=history[-3][1],pow_limit=LIMIT)
        relative = (decode(BASE)+1)/(decode(bits)+1)
        peak = max(peak, relative)
        work = rng.expovariate(1.0)*300*relative
        while now < horizon:
            end = min(horizon, events[idx+1][0] if idx+1<len(events) else horizon)
            rate = events[idx][1]
            capacity = (end-now)*rate
            if rate > 0 and work <= capacity:
                now += work/rate
                longest = max(longest,now-start)
                history.append((h+1,int(now),bits))
                count += 1
                break
            work -= capacity
            now = end
            if idx+1<len(events) and now==events[idx+1][0]:
                idx += 1
            if now>=horizon:
                return Result(count,longest,now-start,peak,"censored")
    return Result(count,longest,0.0,peak,"block_cap" if count>=max_blocks else "horizon")

SCENARIOS = {
    "steady": [(0,1)],
    "single_burst": [(0,1),(3600,65536),(3780,1)],
    "repeat_burst": [(0,1),(3600,65536),(3780,1),(7200,65536),(7380,1),
                     (DAY,65536),(DAY+180,1)],
    "intermittent": [(0,1),(3600,0),(7200,1),(10800,0),(14400,1)],
    "zero_power": [(0,0)],
}

def report():
    out = {}
    for name, events in SCENARIOS.items():
        results = [run(events,7*DAY,seed) for seed in range(32)]
        out[name] = {
            "seeds": len(results),
            "observed_gap_over_24h": sum(max(r.max_completed_gap,r.pending_gap)>DAY for r in results),
            "unfinished_over_24h": sum(r.pending_gap>DAY for r in results),
            "largest_observed_gap_seconds": max(max(r.max_completed_gap,r.pending_gap) for r in results),
            "peak_required_difficulty_ratio": max(r.peak_required_difficulty for r in results),
            "block_caps": sum(r.stop=="block_cap" for r in results),
        }
    return out

if __name__=="__main__":
    print(json.dumps(report(),indent=2))
