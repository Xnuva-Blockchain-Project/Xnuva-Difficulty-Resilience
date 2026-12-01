"""Synthetic RC09 observation-window sensitivity. No real hardware labels."""
import json
import random
from collections import Counter
from resilience.anomaly import Detector, Signal

SCENARIOS={
    "ordinary_cpu":[1]*120,
    "gradual_million":[1]*12+[10**(6*i/120) for i in range(121)]+[1e6]*30,
    "abrupt_million_cpu":[1]*12+[1e6]*120,
    "identical_industrial_power":[1]*12+[1e6]*120,
    "temporary_burst":[1]*12+[65536]*3+[1]*100,
    "sustained_then_collapse":[1]*12+[1e6]*40+[1]*80,
    "repeated_bursts":[1]*12+([65536]*3+[1]*9)*10,
}
def simulate(rates,seed):
    rng=random.Random(seed)
    d=Detector()
    now=0.0
    counts=Counter()
    # Equal expected chainwork windows with gamma-distributed elapsed time
    # (16 independent proofs at fixed rate). This is an abstract observation
    # model, NOT a block timestamp, DAA or network propagation simulation.
    for rate in rates:
        elapsed=rng.gammavariate(16,1)/(16*rate)
        end=now+elapsed
        a=d.observe(work=1,start=now,end=end)
        counts[a.signal.value]+=1
        now=end
    return dict(counts)

def report(seeds=64):
    out={}
    for name,rates in SCENARIOS.items():
        counts=[simulate(rates,s) for s in range(seeds)]
        out[name]={
            "seeds":seeds,
            "runs_with_unresolved_surge":sum(c.get(Signal.SURGE_UNRESOLVED.value,0)>0 for c in counts),
            "runs_with_sustained_increase":sum(c.get(Signal.SUSTAINED_INCREASE.value,0)>0 for c in counts),
            "runs_with_collapse":sum(c.get(Signal.POWER_COLLAPSE.value,0)>0 for c in counts),
            "total_observations":sum(sum(c.values()) for c in counts),
            "signals":dict(sum((Counter(c) for c in counts),Counter())),
            "automatic_pauses":0,
        }
    return out

if __name__=="__main__":
    print(json.dumps(report(),indent=2))
