"""Synthetic noise sensitivity, known baseline, no actual chain simulation."""
import json
import random
from fractions import Fraction
from resilience.volatility_bands import persistent

def report(seeds=128):
    out={}
    for samples in (4,16,64):
        rows={}
        for name,rates in (("ordinary",(1,1,1)),("growth",(1e6,1e6,1e6)),
                           ("temporary_surge",(65536,65536,1)),
                           ("persistent_surge",(65536,65536,65536)),
                           ("collapse",(0.01,0.01,0.01))):
            counts={"stock_style_7pct":0,"stock_style_13pct":0,"stock_style_20pct":0,
                    "reciprocal_tier1":0,"reciprocal_tier2":0,"reciprocal_tier3":0}
            for seed in range(seeds):
                rng=random.Random(seed)
                observed=[Fraction(r*samples/rng.gammavariate(samples,1)) for r in rates]
                for pct in (7,13,20):
                    low=Fraction(100-pct,100)
                    high=Fraction(100+pct,100)
                    counts[f"stock_style_{pct}pct"]+=int(all(x<=low for x in observed) or
                                                         all(x>=high for x in observed))
                b=persistent(observed,Fraction(1))
                for tier in (1,2,3):
                    counts[f"reciprocal_tier{tier}"]+=int(b.tier>=tier)
            rows[name]=counts
        out[str(samples)]={"seeds":seeds,"confirmed_breach_counts":rows}
    return out

if __name__=="__main__":
    print(json.dumps(report(),indent=2))
