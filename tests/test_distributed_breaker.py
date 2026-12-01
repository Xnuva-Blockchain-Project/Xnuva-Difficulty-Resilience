import unittest
from resilience.distributed_breaker import Rule, View, Block, DAY, accepts, report

class DistributedBreaker(unittest.TestCase):
    def test_advisory_never_changes_validity(self):
        for upgraded in (True,False):
            for skew in (-1000,0,1000):
                for delay in (0,1000):
                    for t in (0,DAY-1,DAY,DAY+1):
                        self.assertTrue(accepts(Rule.ADVISORY,View(upgraded,skew,delay),
                                                Block(0,t,t)))
                        self.assertFalse(accepts(Rule.ADVISORY,View(upgraded,skew,delay),
                                                 Block(0,t,t,False)))

    def test_local_clock_disagreement(self):
        b=Block(0,DAY,DAY)
        self.assertFalse(accepts(Rule.LOCAL_DEADLINE,View(clock_offset=-1),b))
        self.assertTrue(accepts(Rule.LOCAL_DEADLINE,View(clock_offset=1),b))

    def test_delayed_trigger_and_partition(self):
        b=Block(0,DAY+30,DAY+30)
        self.assertTrue(accepts(Rule.LOCAL_DEADLINE,View(observed_trigger_at=0),b))
        self.assertFalse(accepts(Rule.LOCAL_DEADLINE,View(observed_trigger_at=60),b))

    def test_legacy_mismatch(self):
        b=Block(0,1,1)
        for rule in (Rule.LOCAL_DEADLINE,Rule.PARENT_TIME,Rule.CANDIDATE_TIME):
            self.assertTrue(accepts(rule,View(upgraded=False),b))
            self.assertFalse(accepts(rule,View(),b))

    def test_parent_time_deadlock(self):
        for now in (DAY,7*DAY,365*DAY):
            self.assertFalse(accepts(Rule.PARENT_TIME,View(),Block(0,now,now)))

    def test_candidate_time_no_proof_of_work_start(self):
        # Both histories have the same visible candidate fields; there
        # is no field proving when the miner actually performed work.
        a=Block(0,DAY,DAY)
        b=Block(0,DAY,DAY)
        self.assertEqual(a,b)
        self.assertTrue(accepts(Rule.CANDIDATE_TIME,View(),a))

    def test_invalid_never_accepted(self):
        for rule in Rule:
            self.assertFalse(accepts(rule,View(),Block(0,DAY,DAY,False)))

    def test_report_counterexamples(self):
        r=report()
        self.assertEqual(r["advisory"]["cases_with_upgraded_disagreement"],0)
        self.assertEqual(r["advisory"]["cases_with_legacy_disagreement"],0)
        self.assertGreater(r["local_deadline"]["cases_with_upgraded_disagreement"],0)
        self.assertTrue(r["parent_time_no_progress"])
        self.assertTrue(r["candidate_time_accepts_hidden_work_fixture"])
