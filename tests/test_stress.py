import unittest
from resilience.stress import run, report, DAY

class Stress(unittest.TestCase):
    def test_reproducible(self):
        events=[(0,1),(3600,65536),(3780,1)]
        self.assertEqual(run(events,DAY,42),run(events,DAY,42))

    def test_zero_power(self):
        r=run([(0,0)],DAY,0)
        self.assertEqual((r.blocks,r.pending_gap,r.stop),(0,DAY,"censored"))

    def test_return_of_power(self):
        r=run([(0,0),(3600,1)],DAY,0)
        self.assertGreater(r.blocks,0)
        self.assertGreaterEqual(r.max_completed_gap,3600)

    def test_invalid_scenarios(self):
        for events in ([],[(1,1)],[(0,-1)],[(0,1),(0,2)],[(0,float("nan"))]):
            with self.assertRaises(ValueError):
                run(events,DAY,0)

    def test_report_integrity(self):
        result=report()
        for r in result.values():
            self.assertEqual(r["seeds"],32)
            self.assertEqual(r["block_caps"],0)
            self.assertLessEqual(r["unfinished_over_24h"],r["observed_gap_over_24h"])
        self.assertEqual(result["zero_power"]["unfinished_over_24h"],32)
        self.assertEqual(result["steady"]["observed_gap_over_24h"],0)
        # We report observed liveness failures rather than hiding them behind
        # a green arithmetic/measurement test.
