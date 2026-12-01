import unittest
from resilience.circuit_breaker import run
from resilience.circuit_breaker_long import SCENARIOS
from resilience.circuit_breaker_compliance import report
from resilience.stress import DAY

class Compliance(unittest.TestCase):
    def test_full_noncooperation_matches_cpu_pause(self):
        for events in SCENARIOS.values():
            for seed in range(3):
                a=run(events,2*DAY,seed,mode="cpu",pause=DAY)
                b=run(events,2*DAY,seed,mode="all",pause=DAY,
                      competing_fraction_during_pause=1)
                self.assertEqual(a,b)

    def test_zero_noncooperation_matches_ideal(self):
        events=SCENARIOS["leaves_after_day"]
        a=run(events,2*DAY,2,mode="all",pause=DAY)
        b=run(events,2*DAY,2,mode="all",pause=DAY,
              competing_fraction_during_pause=0)
        self.assertEqual(a,b)

    def test_fraction_bounds(self):
        for x in (-0.01,1.01,float("nan"),float("inf")):
            with self.assertRaises(ValueError):
                run([(0,1,0)],DAY,0,mode="all",pause=DAY,
                    competing_fraction_during_pause=x)

    def test_inventory(self):
        result=report(seeds=2,horizon=DAY)
        self.assertEqual(len(result),4)
        for rows in result.values():
            self.assertEqual(len(rows),21)
            for row in rows.values():
                self.assertEqual(row["block_caps"],0)
                self.assertGreaterEqual(row["mean_cpu_blocks"],0)
                self.assertLessEqual(row["mean_pause_fraction"],1+1e-10)
