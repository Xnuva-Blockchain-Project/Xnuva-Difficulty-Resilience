import unittest
from resilience.circuit_breaker import run, report, SCENARIOS
from resilience.stress import DAY

class CircuitBreaker(unittest.TestCase):
    def test_no_power(self):
        r=run([(0,0,0)],DAY,0)
        self.assertEqual((r.cpu_blocks,r.competing_blocks,r.pauses,r.pending_gap),(0,0,0,DAY))

    def test_baseline_matches_legacy_stress(self):
        from resilience.stress import run as baseline
        for seed in range(5):
            events=SCENARIOS["incident_like_burst"]
            a=run(events,DAY,seed)
            b=baseline([(t,c+o) for t,c,o in events],DAY,seed)
            self.assertEqual(a.cpu_blocks+a.competing_blocks,b.blocks)
            self.assertAlmostEqual(a.peak_required_difficulty_ratio,b.peak_required_difficulty)
            self.assertAlmostEqual(a.longest_gap,b.max_completed_gap)
            self.assertAlmostEqual(a.pending_gap,b.pending_gap)

    def test_idealized_pause_and_expiry(self):
        # Guaranteed high rate over the initial trigger, then ordinary mining.
        events=[(0,1,65535),(60,1,0)]
        a=run(events,DAY,2,mode="all",pause=900)
        self.assertGreater(a.pauses,0)
        self.assertGreaterEqual(a.longest_gap,900)
        self.assertGreater(a.cpu_blocks,0)
        self.assertLessEqual(a.paused_seconds,a.pauses*900+1e-6)
        self.assertLessEqual(a.paused_seconds,DAY)

    def test_cpu_only_cannot_stop_other_miner(self):
        r=run([(0,0,65536)],DAY,2,mode="cpu",pause=900)
        baseline=run([(0,0,65536)],DAY,2)
        self.assertGreater(r.pauses,0)
        self.assertEqual(r.cpu_blocks,0)
        self.assertEqual(r.competing_blocks,baseline.competing_blocks)
        self.assertEqual(r.longest_gap,baseline.longest_gap)

    def test_no_pause_no_counter(self):
        r=run(SCENARIOS["repeated_bursts"],DAY,3)
        self.assertEqual((r.pauses,r.paused_seconds),(0,0))

    def test_report(self):
        r=report(seeds=2,horizon=DAY)
        for scenario in r.values():
            self.assertEqual(len(scenario),9)
            for row in scenario.values():
                self.assertEqual(row["block_caps"],0)
                self.assertLessEqual(row["pending_over_24h"],row["gaps_over_24h"])
                self.assertLessEqual(row["mean_paused_seconds"],DAY)
                if row["cpu_reward_share"] is not None:
                    self.assertGreaterEqual(row["cpu_reward_share"],0)
                    self.assertLessEqual(row["cpu_reward_share"],1)

    def test_invalid(self):
        for kwargs in ({"mode":"unknown"},{"mode":"all","pause":0},{"pause":300},{"mode":"cpu","pause":-1}):
            with self.assertRaises(ValueError):
                run([(0,1,0)],DAY,0,**kwargs)
