import unittest
from resilience.statistical_warning import Scan, report
from resilience.volatility_retarget import run, SCENARIOS
from resilience.stress import BASE

class StatisticalWarning(unittest.TestCase):
    def test_single_unusual_block_not_enough(self):
        s=Scan()
        s.observe(10,1,0.01,BASE,1)
        self.assertIsNone(s.first)

    def test_extreme_count_at_low_exposure(self):
        s=Scan()
        s.observe(10,20,0.01,BASE,1)
        self.assertEqual(s.first,10)

    def test_no_blocks_never_upper_warning(self):
        s=Scan()
        for t in range(10,1001,10):
            s.observe(t,0,0.1,BASE,1)
        self.assertFalse(s.alerts)

    def test_invalid(self):
        for count,exposure in ((-1,1),(1,-1),(1,float("nan"))):
            with self.assertRaises(ValueError):
                Scan().observe(10,count,exposure,BASE,1)
        with self.assertRaises(ValueError):
            Scan().observe(20,1,1,BASE,1)

    def test_observer_does_not_change_chain_model(self):
        events=SCENARIOS["short_burst"][0]
        s=Scan()
        self.assertEqual(run(events,10,7),run(events,10,7,stat_observer=s.observe))

    def test_report_inventory(self):
        rows=report(seeds=2)
        self.assertEqual(set(rows),set(SCENARIOS))
        for v in rows.values():
            self.assertLessEqual(v["post_event_warning_before_24h_risk"],v["post_event_warning"])
            self.assertEqual(v["executed_pauses"],0)
