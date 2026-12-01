"""RC17: research-only likelihood-ratio warnings under known baseline.

Predictable baseline intensity follows actual simulated target changes.
For a fixed interval and rate multiplier m, log LR = N log(m)-(m-1)A,
where A is integrated baseline intensity. Under the ideal null this
likelihood ratio has expectation at most one. A finite scan uses a union
bound across all predeclared endpoints, lengths and multipliers.
This is not a confidence guarantee for real network data or estimated
baselines, and is never a mining or block admission control.
"""
from collections import deque
import json
import math
from resilience.volatility_retarget import run, SCENARIOS

LENGTHS=(1,3,6,30)
MULTIPLIERS=(2,8,64,65536)

class Scan:
    def __init__(self,horizon=21600,alpha=0.01):
        if type(horizon) is not int or horizon<=0 or horizon%10 or not 0<alpha<1:
            raise ValueError("invalid scan configuration")
        self.horizon=horizon
        self.threshold=math.log((horizon//10)*len(LENGTHS)*len(MULTIPLIERS)/alpha)
        self.windows=deque(maxlen=max(LENGTHS))
        self.last=0
        self.first=None
        self.first_peak=None
        self.alerts=[]

    def observe(self,t,count,exposure,bits,peak):
        if (type(t) is not int or t!=self.last+10 or t>self.horizon
            or type(count) is not int or count<0
            or not math.isfinite(exposure) or exposure<0):
            raise ValueError("invalid statistical observation")
        self.last=t
        self.windows.append((count,exposure))
        windows=list(self.windows)
        for length in LENGTHS:
            if len(windows)<length:
                continue
            n=sum(x[0] for x in windows[-length:])
            a=math.fsum(x[1] for x in windows[-length:])
            if any(n*math.log(m)-(m-1)*a>=self.threshold for m in MULTIPLIERS):
                self.alerts.append((t,peak))
                if self.first is None:
                    self.first=t
                    self.first_peak=peak
                return

def report(seeds=32):
    out={}
    for name,(events,burst_end) in SCENARIOS.items():
        scans=[]
        for seed in range(seeds):
            s=Scan()
            result=run(events,10,seed,stat_observer=s.observe)
            if result["block_cap"]:
                raise RuntimeError("block cap")
            scans.append(s)
        # The event time is used only for reporting, never the detector.
        onset=events[1][0] if len(events)>1 else 3600
        after=[[a for a in s.alerts if a[0]>onset] for s in scans]
        out[name]={
            "seeds":seeds,
            "any_warning":sum(bool(s.alerts) for s in scans),
            "pre_event_warning":sum(any(t<=onset for t,_ in s.alerts) for s in scans),
            "post_event_warning":sum(bool(a) for a in after),
            "post_event_warning_before_24h_risk":sum(bool(a) and a[0][1]<288 for a in after),
            "warning_before_burst_end":None if burst_end is None else
                sum(any(t<burst_end for t,_ in a) for a in after),
            "earliest_post_event_warning":min((a[0][0]-onset for a in after if a),default=None),
            "executed_pauses":0,
        }
    return out

if __name__=="__main__":
    print(json.dumps(report(),indent=2,allow_nan=False))
