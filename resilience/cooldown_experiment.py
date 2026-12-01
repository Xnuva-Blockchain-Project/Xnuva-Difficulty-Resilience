"""Replay synthetic RC11 review requests; not a mining/liveness simulation."""
import json
from fractions import Fraction
from resilience.cooldown import Cooldown, DAY, MAX_PAUSE
from resilience.last_resort import Evidence, Window
from resilience.targets import decode

def report():
    results={}
    horizon=30*DAY
    for name,wait,step,growth,exhausted in (
        ("persistent_review_30min_tier",2*DAY,60,False,True),
        ("persistent_review_24h_tier",8*DAY,60,False,True),
        ("persistent_review_72h_tier",40*DAY,60,False,True),
        ("sustained_growth",40*DAY,60,True,True),
        ("ordinary_measures_remaining",40*DAY,60,False,False),
        ("hourly_repeat_requests",40*DAY,3600,False,True)):
        c=Cooldown()
        bits=0x1c068e1c
        rate=Fraction(1<<256,decode(bits)+1)/wait
        work=int(rate*60*16)+1
        intervals=[]
        count=0
        for t in range(180,horizon,step):
            e=Evidence(rate,0x1e068e1c,bits,
                tuple(Window(t-180+i*60,t-120+i*60,work) for i in range(3)),
                t,True,exhausted,growth)
            s=c.consider(e)
            count+=1
            if s: intervals.append(s)
        exposure=sum(min(s.end,horizon)-s.start for s in intervals)
        # Exact rolling maximum occurs at an interval boundary, or a
        # boundary shifted by seven days.
        edges={0,horizon}
        for s in intervals:
            edges.update((s.start,s.end,s.start-7*DAY,s.end-7*DAY))
        peak=max(sum(max(0,min(s.end,t+7*DAY,horizon)-max(s.start,t))
                     for s in intervals) for t in edges)
        assert peak<=MAX_PAUSE
        results[name]={"requests":count,"model_pauses":len(intervals),
            "model_pause_seconds":exposure,"max_rolling_7d_seconds":peak,
            "model_pause_fraction":exposure/horizon}
    return results

if __name__=="__main__":
    print(json.dumps(report(),indent=2))
