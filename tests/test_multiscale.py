import unittest
from fractions import Fraction
from resilience.multiscale import Observer,report
from resilience.stress import BASE

class Multiscale(unittest.TestCase):
    def test_warning_not_review(self):
        o=Observer(Fraction(1),0)
        o.observe(10,80,BASE,1)
        self.assertEqual(o.warning,10)
        self.assertIsNone(o.review)

    def test_review_requires_three_windows_and_sixty_seconds(self):
        o=Observer(Fraction(1),0)
        for t in range(10,61,10):
            o.observe(t,80,0x1c068e1c,65536)
        self.assertEqual(o.review,60)

    def test_no_work_no_warning(self):
        o=Observer(Fraction(1),0)
        for t in range(10,1001,10):
            o.observe(t,0,BASE,1)
        self.assertIsNone(o.warning)
        self.assertIsNone(o.review)

    def test_sustained_observation(self):
        o=Observer(Fraction(1),0)
        for t in range(10,901,10):
            o.observe(t,80,BASE,1)
        self.assertEqual(o.sustained,900)
        self.assertIsNone(o.review)

    def test_discontinuity(self):
        o=Observer()
        o.observe(10,0,BASE,1)
        with self.assertRaises(ValueError):
            o.observe(30,0,BASE,1)

    def test_report(self):
        r=report(seeds=2)
        self.assertEqual(len(r),6)
        for v in r.values():
            self.assertLessEqual(v["reviews"],v["warnings"])
            self.assertEqual(v["executed_pauses"],0)
