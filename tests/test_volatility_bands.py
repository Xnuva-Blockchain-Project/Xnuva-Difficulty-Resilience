import unittest
from dataclasses import replace
from fractions import Fraction as F
from resilience.volatility_bands import band,persistent,evaluate,Band,Direction
from resilience.last_resort import Evidence,Window
from resilience.targets import decode

def evidence():
    rate=F(1<<256,decode(0x1e068e1c)+1)/300
    work=int(rate*60*65536)
    return Evidence(rate,0x1e068e1c,0x1c068e1c,
        tuple(Window(i*60,(i+1)*60,work) for i in range(3)),180,True,True)

class VolatilityBands(unittest.TestCase):
    def test_exact_reciprocal_boundaries(self):
        for m,tier in ((2,1),(4,2),(8,3)):
            self.assertEqual(band(F(m),F(1)),Band(Direction.UP,tier))
            self.assertEqual(band(F(1,m),F(1)),Band(Direction.DOWN,tier))
            self.assertEqual(band(F(m)-F(1,100),F(1)).tier,tier-1)
            self.assertEqual(band(F(1,m)+F(1,1000),F(1)).tier,tier-1)

    def test_no_absolute_ceiling(self):
        for scale in (1,10**6,10**18):
            self.assertEqual(band(F(8*scale),F(scale)),Band(Direction.UP,3))
            self.assertEqual(band(F(scale),F(scale)),Band(Direction.NORMAL,0))

    def test_persistent_minimum(self):
        self.assertEqual(persistent([F(8),F(4),F(2)],F(1)),Band(Direction.UP,1))
        self.assertEqual(persistent([F(1,8),F(1,4),F(1,2)],F(1)),Band(Direction.DOWN,1))

    def test_mixed_not_confirmed(self):
        self.assertEqual(persistent([F(8),F(1),F(8)],F(1)),Band(Direction.MIXED,0))
        self.assertEqual(persistent([F(8),F(1,8),F(8)],F(1)),Band(Direction.MIXED,0))

    def test_zero_and_bad_reference(self):
        self.assertEqual(band(F(0),F(1)),Band(Direction.DOWN,3))
        with self.assertRaises(ValueError): band(F(1),F(0))
        with self.assertRaises(ValueError): band(F(-1),F(1))

    def test_two_references(self):
        e=evidence()
        a=evaluate(e,e.stable_rate*65536)
        self.assertEqual(a.short_band,Band(Direction.NORMAL,0))
        self.assertEqual(a.stable_band,Band(Direction.UP,3))
        self.assertTrue(a.review)

    def test_last_resort_gate(self):
        e=evidence()
        for x in (replace(e,sustained_growth=True),replace(e,ordinary_measures_exhausted=False),
                  replace(e,required_bits=e.stable_bits)):
            self.assertFalse(evaluate(x,e.stable_rate).review)
        self.assertIsNone(evaluate(replace(e,verified_current_chain=False),e.stable_rate))
        self.assertIsNone(evaluate(e,F(0)))

    def test_downside_diagnostic_only(self):
        e=evidence()
        w=tuple(Window(v.start,v.end,0) for v in e.windows)
        a=evaluate(replace(e,windows=w),e.stable_rate)
        self.assertEqual(a.stable_band,Band(Direction.DOWN,3))
        self.assertFalse(a.review)
