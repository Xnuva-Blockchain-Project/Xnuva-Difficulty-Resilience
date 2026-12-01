import unittest
from dataclasses import replace
from fractions import Fraction
from resilience.cooldown import Cooldown, State, DAY, REARM, MAX_PAUSE
from resilience.last_resort import Evidence, Window
from resilience.targets import decode

def review(now=180, wait=40*DAY):
    bits=0x1c068e1c
    rate=Fraction(1<<256,decode(bits)+1)/wait
    work=int(rate*60*16)+1
    return Evidence(rate,0x1e068e1c,bits,
        tuple(Window(now-180+i*60,now-120+i*60,work) for i in range(3)),
        now,True,True)

class CooldownTests(unittest.TestCase):
    def test_adaptive_duration(self):
        for wait,duration in ((2*DAY,1800),(7*DAY,1800),(8*DAY,DAY),
                              (30*DAY,DAY),(31*DAY,MAX_PAUSE)):
            s=Cooldown().consider(review(wait=wait))
            self.assertEqual(s.end-s.start,duration)

    def test_last_resort_only(self):
        e=review()
        for bad in (replace(e,verified_current_chain=False),
                    replace(e,sustained_growth=True),
                    replace(e,ordinary_measures_exhausted=False)):
            self.assertIsNone(Cooldown().consider(bad))

    def test_fixed_expiry_no_extension(self):
        c=Cooldown()
        s=c.consider(review())
        for now in (180,181,3600,s.end-1):
            self.assertIsNone(c.consider(review(now)))
            self.assertEqual(c.schedule,s)
        self.assertEqual(c.state(s.end),State.REARM_WAIT)
        self.assertEqual(c.state(s.end+REARM),State.AVAILABLE)

    def test_rearm_needs_new_evidence(self):
        c=Cooldown()
        s=c.consider(review())
        t=s.end+REARM
        self.assertIsNone(c.consider(review(t-1)))
        self.assertIsNone(c.consider(review(t)))
        self.assertIsNone(c.consider(review(t+179)))
        self.assertIsNotNone(c.consider(review(t+180)))

    def test_monotonic_clock(self):
        c=Cooldown()
        c.consider(review())
        for t in (179,-1,180.5):
            with self.assertRaises(ValueError):
                c.state(t)

    def test_repeat_request_budget(self):
        c=Cooldown()
        intervals=[]
        for t in range(180,60*DAY,3600):
            s=c.consider(review(t))
            if s: intervals.append(s)
        self.assertGreater(len(intervals),1)
        self.assertTrue(all(b.start-a.end>=REARM for a,b in zip(intervals,intervals[1:])))
        for t in range(0,60*DAY,3600):
            exposure=sum(max(0,min(s.end,t+7*DAY)-max(s.start,t)) for s in intervals)
            self.assertLessEqual(exposure,MAX_PAUSE)
