"""Offline timed circuit-breaker experiment; never used by a node.

Global mode defaults to a simultaneous halt by ALL miners, with no private
work during the pause. This optimistic bound is NOT an implementable
consensus design. Optional competing_fraction_during_pause models partial
or full noncompliance on the public chain, NOT private work or rejection.
CPU-only mode leaves the competing miner unrestricted.
Legacy retarget arithmetic is identical in all experiments.
"""
from dataclasses import dataclass
import json
import math
import random
from statistics import mean
from resilience.stress import BASE, LIMIT, DAY
from resilience.targets import decode, europa_legacy_next_bits


@dataclass(frozen=True)
class Result:
    cpu_blocks: int
    competing_blocks: int
    pauses: int
    paused_seconds: float
    peak_required_difficulty_ratio: float
    longest_gap: float
    pending_gap: float
    capped: bool


def run(events, horizon, seed, *, mode="none", pause=0, max_blocks=100000,
        competing_fraction_during_pause=0.0):
    """Rates in units of expected CPU work per second at BASE.

    Each event is (elapsed seconds, CPU rate, competing rate).
    Trigger after four consecutive completed gaps averaging <=60 seconds
    (one fifth of normal target spacing); fixed duration, no extension.
    Clear the observation window on triggering; do not rearm during pause.
    """
    if (mode not in ("none", "all", "cpu") or
        not math.isfinite(pause) or pause < 0 or
        not math.isfinite(competing_fraction_during_pause) or
        not 0 <= competing_fraction_during_pause <= 1 or
        (mode != "all" and competing_fraction_during_pause != 0) or
        (mode == "none") != (pause == 0) or
        not math.isfinite(horizon) or horizon <= 0 or max_blocks < 1 or
        not events or events[0][0] != 0 or
        any(not all(math.isfinite(v) and v >= 0 for v in e) for e in events) or
        any(len(e) != 3 for e in events) or
        any(a[0] >= b[0] for a,b in zip(events, events[1:]))):
        raise ValueError("invalid circuit breaker scenario")
    work_rng = random.Random(seed)
    owner_rng = random.Random(seed ^ 0xA53B)
    history = [(100,-600,BASE),(101,-300,BASE),(102,0,BASE)]
    now = 0.0
    until = 0.0
    idx = cpu = other = pauses = 0
    paused_seconds = longest = 0.0
    peak = 1.0
    gaps = []
    while now < horizon and cpu+other < max_blocks:
        start = now
        h, stamp, bits = history[-1]
        bits = europa_legacy_next_bits(parent_height=h,parent_bits=bits,
            parent_time=stamp,retarget_reference_time=history[-3][1],pow_limit=LIMIT)
        relative = (decode(BASE)+1)/(decode(bits)+1)
        peak = max(peak, relative)
        budget = work_rng.expovariate(1.0)*300*relative
        while now < horizon:
            active = now < until
            end = min(horizon, events[idx+1][0] if idx+1<len(events) else horizon,
                      until if active else horizon)
            _, cr, ar = events[idx]
            if active:
                cr = 0.0
                if mode == "all":
                    ar *= competing_fraction_during_pause
            total = cr+ar
            capacity = (end-now)*total
            if total > 0 and budget < capacity:
                delta = budget/total
                now += delta
                if active:
                    paused_seconds += delta
                gap = now-start
                longest = max(longest,gap)
                if owner_rng.random() < cr/total:
                    cpu += 1
                else:
                    other += 1
                history.append((h+1,int(now),bits))
                if not active and mode != "none":
                    gaps.append(gap)
                    gaps = gaps[-4:]
                    if len(gaps)==4 and sum(gaps)<=240:
                        pauses += 1
                        until = now+pause
                        gaps.clear()
                break
            budget -= capacity
            if active:
                paused_seconds += end-now
            now = end
            if idx+1<len(events) and now==events[idx+1][0]:
                idx += 1
            if now>=horizon:
                return Result(cpu,other,pauses,paused_seconds,peak,longest,now-start,False)
    return Result(cpu,other,pauses,paused_seconds,peak,longest,0.0,cpu+other>=max_blocks)


SCENARIOS = {
    "cpu_only": [(0,1,0)],
    "incident_like_burst": [(0,1,0),(3600,1,65535),(3780,1,0)],
    "repeated_bursts": [(0,1,0),(3600,1,65535),(3780,1,0),
        (7200,1,65535),(7380,1,0),(DAY,1,65535),(DAY+180,1,0)],
    "persistent_dominance": [(0,1,0),(3600,1,65535)],
    "recurring_high_power": [(0,1,0)] + [
        event for start in range(3600,7*DAY,3600)
        for event in ((start,1,65535),(start+180,1,0))],
}


def report(seeds=32, horizon=7*DAY):
    out = {}
    for name, events in SCENARIOS.items():
        out[name] = {}
        for mode, pause in [("none",0)]+[
                (m,p) for m in ("all","cpu") for p in (300,900,1800,3600)]:
            results = [run(events,horizon,s,mode=mode,pause=pause) for s in range(seeds)]
            cb = sum(r.cpu_blocks for r in results)
            ab = sum(r.competing_blocks for r in results)
            out[name][f"{mode}_{pause}s"] = {
                "seeds":seeds,
                "mean_cpu_blocks":mean(r.cpu_blocks for r in results),
                "mean_competing_blocks":mean(r.competing_blocks for r in results),
                "cpu_reward_share":cb/(cb+ab) if cb+ab else None,
                "mean_pauses":mean(r.pauses for r in results),
                "mean_paused_seconds":mean(r.paused_seconds for r in results),
                "worst_required_difficulty_ratio":max(r.peak_required_difficulty_ratio for r in results),
                "gaps_over_24h":sum(max(r.longest_gap,r.pending_gap)>DAY for r in results),
                "pending_over_24h":sum(r.pending_gap>DAY for r in results),
                "block_caps":sum(r.capped for r in results),
            }
    return out


if __name__ == "__main__":
    print(json.dumps(report(),indent=2,allow_nan=False))
