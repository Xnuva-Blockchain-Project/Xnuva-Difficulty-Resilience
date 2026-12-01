"""Permanent screenshot-derived observation regression (not full header replay).

EZHScan ERA analytics, screenshot supplied 2026-12-01 13:32:47.
All rows display 2026-11-29 22:19 at minute precision.
Reported difficulty decimals are transcribed from the screenshot.
No assertion about exact seconds, receipt times or miner identity.
"""
from decimal import Decimal
import unittest
from resilience.targets import decode, europa_legacy_next_bits

ROWS = (
    (14201, "0.0023835984855539"),
    (14202, "0.00059589962138847"),
    (14203, "0.00059589962138847"),
    (14204, "0.0023835984855539"),
    (14205, "0.0023835984855539"),
    (14206, "0.0095343939422155"),
    (14207, "0.0095343939422155"),
    (14208, "0.038137575768862"),
    (14209, "0.038137575768862"),
    (14210, "0.15255030307545"),
    (14211, "0.15255030307545"),
    (14212, "0.61020121230179"),
)
DISPLAY_MINUTE = "2026-11-29 22:19"
BASE = 0x1e068e1c
LIMIT = (1 << 236) - 1

class ExplorerIncident(unittest.TestCase):
    def test_reported_difficulty_trajectory(self):
        values = {height: Decimal(value) for height, value in ROWS}
        self.assertEqual(list(values), list(range(14201,14213)))
        for height in range(14204,14213,2):
            ratio = values[height]/values[height-2]
            self.assertLess(abs(ratio-4),Decimal("1e-12"))
        for height in range(14203,14212,2):
            self.assertEqual(values[height],values[height-1])
        ratio=values[14212]/values[14202]
        self.assertLess(abs(ratio-1024),Decimal("1e-9"))

    def test_compatible_synthetic_retarget(self):
        # Use synthetic equal seconds consistent with the minute display.
        # Not a claim that historical headers have identical timestamps.
        bits=BASE
        for height in range(14203,14213):
            bits=europa_legacy_next_bits(parent_height=height-1,
                parent_bits=bits,parent_time=0,retarget_reference_time=0,
                pow_limit=LIMIT)
            self.assertEqual(decode(BASE)//decode(bits),4**((height-14202)//2))
        self.assertEqual(bits,0x1d01a387)
