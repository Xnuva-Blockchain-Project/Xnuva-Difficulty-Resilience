"""RC15: fixed-time observed work with legacy retarget feedback.

Offline public-chain model, no intervention, no network or private forks.
Rates are normalized to BASE expected work per 300 seconds. The known
pre-event baseline is an optimistic fixture; never use future rate data
for a review. Ordinary measures exhaustion is a hypothetical input.
"""
from collections import deque
from fractions import Fraction
import json
import math
import random
from resilience.stress import BASE,LIMIT
from resilience.targets import decode,europa_legacy_next_bits
from resilience.last_resort import Evidence,Window
from resilience.volatility_bands import evaluate
from resilience.anomaly import Detector,Signal

STABLE=Fraction(1<<256,decode(BASE)+1)/300
SCENARIOS={
    "steady":([(0,1)],None),
    "short_burst":([(0,1),(3600,65536),(3780,1)],3780),
    "long_burst":([(0,1),(3600,65536),(5400,1)],5400),
    "abrupt_adoption":([(0,1),(3600,1000000)],None),
    "gradual_adoption":([(0,1)]+[(3600+i*300,2**i) for i in range(1,21)],None),
    "power_loss":([(0,1),(3600,0)],None),
}
def run(events, width, seed, horizon=21600, max_blocks=100000, observer=None, stat_observer=None):
    if width<=0 or horizon%width or horizon<=0:
        raise ValueError("invalid observation horizon")
    rng=random.Random(seed)
    history=deque([(100,-600,BASE),(101,-300,BASE),(102,0,BASE)],maxlen=3)
    detector=Detector()
    now=0.0
    boundary=width
    idx=blocks=work=reviews=0
    windows=deque(maxlen=3)
    exposure=0.0
    window_blocks=0
    first_review=None
    peak=1.0
    growth=False
    first_surge=None
    def required():
        h,stamp,bits=history[-1]
        return europa_legacy_next_bits(parent_height=h,parent_bits=bits,
            parent_time=stamp,retarget_reference_time=history[0][1],pow_limit=LIMIT)
    bits=required()
    budget=rng.expovariate(1)
    while now<horizon and blocks<max_blocks:
        target=decode(bits)
        rel=(decode(BASE)+1)/(target+1)
        peak=max(peak,rel)
        rate=events[idx][1]/(300*rel)
        next_event=events[idx+1][0] if idx+1<len(events) else horizon
        end=min(boundary,next_event,horizon)
        capacity=(end-now)*rate
        if rate>0 and budget<capacity:
            delta=budget/rate
            exposure+=delta/(300*rel)
            window_blocks+=1
            now+=delta
            work+=(1<<256)//(target+1)
            history.append((history[-1][0]+1,int(now),bits))
            blocks+=1
            bits=required()
            budget=rng.expovariate(1)
            continue
        budget-=capacity
        exposure+=(end-now)/(300*rel)
        now=end
        if now==boundary:
            if stat_observer is not None:
                stat_observer(boundary,window_blocks,exposure,bits,peak)
            exposure=0.0
            window_blocks=0
            if observer is not None:
                observer(boundary,work,bits,peak)
            a=detector.observe(work=work,start=boundary-width,end=boundary)
            if a.signal==Signal.SUSTAINED_INCREASE: growth=True
            if a.signal in (Signal.POWER_COLLAPSE,Signal.LOW_POWER,Signal.SUSTAINED_DECREASE):
                growth=False
            windows.append(Window(boundary-width,boundary,work))
            if len(windows)==3 and boundary>=3600:
                e=Evidence(STABLE,BASE,bits,tuple(windows),boundary,True,True,growth)
                # Reference is known from fixture, NOT from future events.
                result=evaluate(e,STABLE)
                if result and result.stable_band.tier>=3 and result.stable_band.direction.value=="up":
                    if first_surge is None: first_surge=boundary
                if result and result.review:
                    reviews+=1
                    if first_review is None: first_review=boundary
            work=0
            boundary+=width
        if idx+1<len(events) and now==next_event:
            idx+=1
    return {"blocks":blocks,"first_surge":first_surge,"first_review":first_review,
            "reviews":reviews,"peak_relative_required_difficulty":peak,
            "block_cap":blocks>=max_blocks}

def report(seeds=32):
    out={}
    for width in (30,60,300):
        rows={}
        for name,(events,burst_end) in SCENARIOS.items():
            rs=[run(events,width,s) for s in range(seeds)]
            rows[name]={
                "seeds":seeds,
                "confirmed_upper_band":sum(r["first_surge"] is not None for r in rs),
                "emergency_reviews":sum(r["first_review"] is not None for r in rs),
                "review_before_burst_end":None if burst_end is None else sum(
                    r["first_review"] is not None and r["first_review"]<burst_end for r in rs),
                "earliest_review":min((r["first_review"] for r in rs if r["first_review"] is not None),default=None),
                "max_required_difficulty_ratio":max(r["peak_relative_required_difficulty"] for r in rs),
                "block_caps":sum(r["block_cap"] for r in rs),
            }
        out[str(width)]=rows
    return out

if __name__=="__main__":
    print(json.dumps(report(),indent=2,allow_nan=False))
