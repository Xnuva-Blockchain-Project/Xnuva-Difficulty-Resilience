import unittest
from dataclasses import replace
from fractions import Fraction
from resilience.last_resort import Evidence, Window, Status, assess
from resilience.targets import decode
from resilience.stress import BASE

# Fixed synthetic work observations, not historical arrival timestamps.
BASE_RATE=Fraction(1<<256,decode(BASE)+1)/300
def fixture():
    rate=BASE_RATE
    work=int(rate*60*65536)
    return Evidence(rate,BASE,0x1c068e1c,
        tuple(Window(i*60,(i+1)*60,work) for i in range(3)),180,True,True)

class LastResort(unittest.TestCase):
    def test_all_conditions_review_only(self):
        self.assertEqual(assess(fixture()),Status.REVIEW)

    def test_ordinary_measures_first(self):
        self.assertEqual(assess(replace(fixture(),ordinary_measures_exhausted=False)),
                         Status.ORDINARY_PROTECTIONS_FIRST)

    def test_rapid_genuine_adoption(self):
        self.assertEqual(assess(replace(fixture(),sustained_growth=True)),Status.MONITOR)

    def test_no_surge(self):
        e=fixture()
        w=tuple(Window(v.start,v.end,int(BASE_RATE*60)) for v in e.windows)
        self.assertEqual(assess(replace(e,windows=w)),Status.MONITOR)

    def test_insufficient_escalation(self):
        self.assertEqual(assess(replace(fixture(),required_bits=BASE)),Status.MONITOR)

    def test_escalation_but_wait_under_day(self):
        self.assertEqual(assess(replace(fixture(),required_bits=0x1d68e1c0)),Status.MONITOR)

    def test_short_surge(self):
        e=fixture()
        w=e.windows[:2]+(Window(120,180,int(BASE_RATE*60)),)
        self.assertEqual(assess(replace(e,windows=w)),Status.MONITOR)

    def test_unverified_stale_future_overlap_gap(self):
        e=fixture()
        for bad in (replace(e,verified_current_chain=False),replace(e,current_time=481),
                    replace(e,current_time=179),replace(e,windows=e.windows[:2]),
                    replace(e,windows=(e.windows[0],Window(59,120,1),e.windows[2])),
                    replace(e,windows=(e.windows[0],Window(61,120,1),e.windows[2])),
                    replace(e,required_bits=0),replace(e,stable_rate=Fraction(0))):
            self.assertEqual(assess(bad),Status.INSUFFICIENT_EVIDENCE)

    def test_same_aggregate_observations_same_result(self):
        self.assertEqual(assess(fixture()),assess(fixture()))

    def test_repeated_review_never_actuates(self):
        self.assertEqual({assess(fixture()) for _ in range(100)},{Status.REVIEW})
        self.assertNotIn("activate",[s.value for s in Status])
