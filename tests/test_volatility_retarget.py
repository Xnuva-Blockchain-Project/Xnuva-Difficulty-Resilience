import unittest
from resilience.volatility_retarget import run,report,SCENARIOS

class VolatilityRetarget(unittest.TestCase):
    def test_deterministic(self):
        events=SCENARIOS["short_burst"][0]
        self.assertEqual(run(events,60,7),run(events,60,7))

    def test_no_work_no_review(self):
        r=run([(0,0)],60,0)
        self.assertEqual(r["blocks"],0)
        self.assertIsNone(r["first_review"])

    def test_window_alignment(self):
        r=run(SCENARIOS["long_burst"][0],60,1)
        for k in ("first_surge","first_review"):
            if r[k] is not None:
                self.assertEqual(r[k]%60,0)

    def test_zero_power_after_baseline(self):
        r=run(SCENARIOS["power_loss"][0],30,1)
        self.assertIsNone(r["first_review"])

    def test_inventory(self):
        rows=report(seeds=2)
        self.assertEqual(set(rows),{"30","60","300"})
        for v in rows.values():
            self.assertEqual(set(v),set(SCENARIOS))
            for x in v.values():
                self.assertEqual(x["block_caps"],0)
                self.assertLessEqual(x["emergency_reviews"],2)
                self.assertLessEqual(x["confirmed_upper_band"],2)
