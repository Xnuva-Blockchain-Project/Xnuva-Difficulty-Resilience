"""Offline sensitivity to noncooperation; no block rejection or private forks."""
import json
from statistics import mean
from resilience.circuit_breaker import run
from resilience.circuit_breaker_long import SCENARIOS
from resilience.stress import DAY

FRACTIONS=(0,0.01,0.1,0.5,1)
DURATIONS=(1800,DAY,3*DAY,7*DAY)

def report(seeds=32,horizon=30*DAY):
    out={}
    for name in ("short_surge","leaves_after_day","leaves_after_three_days","persistent_power"):
        events=SCENARIOS[name]
        out[name]={}
        for fraction,pause in [(None,0)]+[(f,p) for f in FRACTIONS for p in DURATIONS]:
            rs=[run(events,horizon,s,mode="none" if fraction is None else "all",
                pause=pause,competing_fraction_during_pause=fraction or 0) for s in range(seeds)]
            key="baseline" if fraction is None else f"fraction_{fraction}_pause_{pause}"
            out[name][key]={
                "seeds":seeds,
                "mean_cpu_blocks":mean(x.cpu_blocks for x in rs),
                "mean_competing_blocks":mean(x.competing_blocks for x in rs),
                "mean_pause_count":mean(x.pauses for x in rs),
                "mean_pause_fraction":mean(x.paused_seconds/horizon for x in rs),
                "gaps_over_7d":sum(max(x.longest_gap,x.pending_gap)>7*DAY for x in rs),
                "worst_required_difficulty_ratio":max(x.peak_required_difficulty_ratio for x in rs),
                "block_caps":sum(x.capped for x in rs),
            }
    return out

if __name__=="__main__":
    print(json.dumps(report(),indent=2,allow_nan=False))
