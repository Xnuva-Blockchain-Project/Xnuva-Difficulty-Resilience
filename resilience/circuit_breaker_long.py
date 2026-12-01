"""Offline multi-day cooling-off sensitivity study, not consensus code."""
import json
from statistics import mean
from resilience.circuit_breaker import run
from resilience.stress import DAY

START = 3600
POWER = 65535
SCENARIOS = {
    "ordinary_cpu": [(0,1,0)],
    "short_surge": [(0,1,0),(START,1,POWER),(START+180,1,0)],
    "leaves_after_day": [(0,1,0),(START,1,POWER),(START+DAY,1,0)],
    "leaves_after_three_days": [(0,1,0),(START,1,POWER),(START+3*DAY,1,0)],
    "persistent_power": [(0,1,0),(START,1,POWER)],
}
DURATIONS = (1800, DAY, 2*DAY, 3*DAY, 7*DAY)


def report(seeds=32, horizon=30*DAY):
    out = {}
    for name, events in SCENARIOS.items():
        out[name] = {}
        for mode,pause in [("none",0)]+[(m,p) for m in ("all","cpu") for p in DURATIONS]:
            rs=[run(events,horizon,s,mode=mode,pause=pause) for s in range(seeds)]
            cpu=sum(r.cpu_blocks for r in rs)
            total=cpu+sum(r.competing_blocks for r in rs)
            out[name][f"{mode}_{pause}s"]={
                "seeds":seeds,
                "mean_cpu_blocks":mean(r.cpu_blocks for r in rs),
                "mean_competing_blocks":mean(r.competing_blocks for r in rs),
                "cpu_reward_share":cpu/total if total else None,
                "mean_pause_count":mean(r.pauses for r in rs),
                "mean_pause_fraction":mean(r.paused_seconds/horizon for r in rs),
                "worst_required_difficulty_ratio":max(r.peak_required_difficulty_ratio for r in rs),
                "longest_observed_gap_days":max(max(r.longest_gap,r.pending_gap) for r in rs)/DAY,
                "gaps_over_7d":sum(max(r.longest_gap,r.pending_gap)>7*DAY for r in rs),
                "pending_over_7d":sum(r.pending_gap>7*DAY for r in rs),
                "block_caps":sum(r.capped for r in rs),
            }
    return out

if __name__=="__main__":
    print(json.dumps(report(),indent=2,allow_nan=False))
