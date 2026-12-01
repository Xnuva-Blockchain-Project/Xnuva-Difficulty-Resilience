import unittest
from resilience.anomaly import Detector, Signal

def trace(rates):
    d=Detector()
    return [d.observe(work=r*300,start=i*300,end=(i+1)*300)
            for i,r in enumerate(rates)]

class Anomaly(unittest.TestCase):
    def test_million_miners_no_ceiling(self):
        r=trace([1]*12+[1000000]*20)
        self.assertEqual(r[12].signal,Signal.SURGE_UNRESOLVED)
        self.assertIn(Signal.SUSTAINED_INCREASE,[a.signal for a in r])
        self.assertEqual(r[-1].signal,Signal.NORMAL)
        self.assertEqual(r[-1].baseline,1000000)
        self.assertTrue(all(a.advisory_only for a in r))

    def test_same_work_cannot_identify_ownership(self):
        # Same trace: million people or one large operation.
        self.assertEqual(trace([1]*12+[1e6]*20),trace([1]*12+[1e6]*20))

    def test_burst_and_collapse(self):
        r=trace([1]*12+[65536]*3+[1]*4)
        self.assertEqual(r[12].signal,Signal.SURGE_UNRESOLVED)
        self.assertEqual(r[15].signal,Signal.POWER_COLLAPSE)
        self.assertEqual(r[-1].signal,Signal.NORMAL)

    def test_sustained_then_departure(self):
        r=trace([1]*12+[1e6]*20+[1])
        self.assertEqual(r[-1].signal,Signal.POWER_COLLAPSE)

    def test_normal_and_gradual(self):
        r=trace([1]*12+[1.02**i for i in range(500)])
        self.assertTrue(all(a.signal in (Signal.WARMUP,Signal.NORMAL) for a in r))
        self.assertGreater(r[-1].baseline,1000)

    def test_zero_and_reset(self):
        d=Detector()
        self.assertEqual(d.observe(work=0,start=0,end=300).signal,Signal.WARMUP)
        with self.assertRaises(ValueError):
            d.observe(work=1,start=400,end=500)
        d.reset()
        self.assertEqual(d.observe(work=1,start=400,end=500).signal,Signal.WARMUP)

    def test_invalid(self):
        for w,s,e in ((-1,0,1),(1,1,1),(float("nan"),0,1),(1,0,float("inf"))):
            with self.assertRaises(ValueError):
                Detector().observe(work=w,start=s,end=e)

    def test_sustained_lower_regime_rebases(self):
        r=trace([1]*12+[1e6]*20+[1]*12)
        self.assertEqual(r[32].signal,Signal.POWER_COLLAPSE)
        self.assertEqual(r[37].signal,Signal.SUSTAINED_DECREASE)
        self.assertEqual(r[-1].signal,Signal.NORMAL)
        self.assertEqual(r[-1].baseline,1)
        self.assertTrue(all(a.advisory_only for a in r))

    def test_no_rebase_on_zero(self):
        r=trace([1]*12+[1e6]*20+[0]*40)
        self.assertEqual(r[32].signal,Signal.POWER_COLLAPSE)
        self.assertEqual(r[-1].signal,Signal.LOW_POWER)
        self.assertEqual(r[-1].baseline,1e6)
        self.assertNotIn(Signal.SUSTAINED_DECREASE,[a.signal for a in r])

    def test_zero_interrupts_lower_regime(self):
        r=trace([1]*12+[1e6]*20+[1]*3+[0]+[1]*5)
        self.assertNotIn(Signal.SUSTAINED_DECREASE,[a.signal for a in r])
        self.assertEqual(r[-1].baseline,1e6)

    def test_normal_return_interrupts_lower_regime(self):
        r=trace([1]*12+[1e6]*20+[1]*3+[1e6]+[1]*5)
        self.assertNotIn(Signal.SUSTAINED_DECREASE,[a.signal for a in r])
        self.assertEqual(r[-1].baseline,1e6)

    def test_repeated_adoption_after_downward_rebase(self):
        r=trace([1]*12+[1e6]*20+[1]*12+[1e6]*20)
        self.assertEqual(sum(a.signal==Signal.SUSTAINED_INCREASE for a in r),2)
        self.assertEqual(sum(a.signal==Signal.SUSTAINED_DECREASE for a in r),1)
        self.assertEqual(r[-1].baseline,1e6)
