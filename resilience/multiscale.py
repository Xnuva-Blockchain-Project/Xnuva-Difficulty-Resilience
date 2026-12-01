"""RC16: multiple causal observation horizons, advisory only."""
from collections import deque
from fractions import Fraction
import json
from resilience.last_resort import Evidence, Window, Status, assess
from resilience.volatility_retarget import run, SCENARIOS, STABLE
from resilience.stress import BASE

class Observer:
    def __init__(self, stable=STABLE, start=3600):
        if stable<=0 or start<0:
            raise ValueError("invalid reference")
        self.stable=stable
        self.start=start
        self.windows=deque(maxlen=90)
        self.last=None
        self.warning=None
        self.warning_peak=None
        self.review=None
        self.review_peak=None
        self.sustained=None

    def observe(self,t,work,bits,peak):
        if work<0 or t%10 or (self.last is not None and t!=self.last+10):
            raise ValueError("invalid observation")
        self.last=t
        self.windows.append(Window(t-10,t,work))
        w=list(self.windows)
        if t<self.start:
            return
        def elevated(items):
            return sum(x.work for x in items)>=8*self.stable*10*len(items)
        if elevated(w[-1:]) and self.warning is None:
            self.warning=t
            self.warning_peak=peak
        # Confirm support across three disjoint five-minute intervals.
        # No claim about hardware or future intent.
        growth=len(w)==90 and all(elevated(w[i:i+30]) for i in (0,30,60))
        if growth and self.sustained is None:
            self.sustained=t
        # Fast warning and longer horizons are correlated, not independent
        # evidence. RC11 still requires three disjoint 10s windows.
        # Ordinary measures exhaustion is hypothetical in this experiment.
        if len(w)>=6 and elevated(w[-3:]) and elevated(w[-6:]):
            e=Evidence(self.stable,BASE,bits,tuple(w[-3:]),t,True,True,growth)
            if assess(e)==Status.REVIEW and self.review is None:
                self.review=t
                self.review_peak=peak

def report(seeds=32):
    out={}
    for name,(events,burst_end) in SCENARIOS.items():
        obs=[]
        for seed in range(seeds):
            o=Observer()
            result=run(events,10,seed,observer=o.observe)
            if result["block_cap"]:
                raise RuntimeError("censored by block cap")
            obs.append(o)
        def before(end,field):
            return sum(getattr(o,field) is not None and getattr(o,field)<end for o in obs)
        out[name]={
            "seeds":seeds,
            "warnings":sum(o.warning is not None for o in obs),
            "warnings_before_burst_end":None if burst_end is None else before(burst_end,"warning"),
            "warnings_before_24h_risk":sum(o.warning_peak is not None and o.warning_peak<288 for o in obs),
            "reviews":sum(o.review is not None for o in obs),
            "reviews_before_burst_end":None if burst_end is None else before(burst_end,"review"),
            "sustained_high_work":sum(o.sustained is not None for o in obs),
            "earliest_warning":min((o.warning for o in obs if o.warning is not None),default=None),
            "earliest_review":min((o.review for o in obs if o.review is not None),default=None),
            "executed_pauses":0,
        }
    return out

if __name__=="__main__":
    print(json.dumps(report(),indent=2,allow_nan=False))
