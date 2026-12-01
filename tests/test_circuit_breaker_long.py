import unittest
from resilience.circuit_breaker_long import report, SCENARIOS, DURATIONS
from resilience.stress import DAY

class LongCircuitBreaker(unittest.TestCase):
    def test_inventory_and_bounds(self):
        results=report(seeds=2,horizon=2*DAY)
        self.assertEqual(set(results),set(SCENARIOS))
        for rows in results.values():
            self.assertEqual(len(rows),1+2*len(DURATIONS))
            self.assertEqual(rows["none_0s"]["mean_pause_fraction"],0)
            for r in rows.values():
                self.assertEqual(r["block_caps"],0)
                self.assertGreaterEqual(r["mean_pause_fraction"],0)
                self.assertLessEqual(r["mean_pause_fraction"],1+1e-10)
                self.assertLessEqual(r["pending_over_7d"],r["gaps_over_7d"])
                self.assertLessEqual(r["longest_observed_gap_days"],2+1e-10)
