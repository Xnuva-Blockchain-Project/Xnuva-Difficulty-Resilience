import unittest
from resilience.targets import decode, encode, asert_next_bits, europa_legacy_next_bits, trunc_div

LIMIT = (1 << 236) - 1
BASE = 0x1e068e1c


class Targets(unittest.TestCase):
    def test_compact_roundtrip(self):
        for bits in (0x01010000, 0x1d00ffff, BASE, 0x1c068e1c, 0x1e0fffff):
            self.assertEqual(encode(decode(bits)), bits)
        for bits in (0, 0x1d80ffff, 0x23010000):
            with self.assertRaises(ValueError):
                decode(bits)

    def test_truncation(self):
        self.assertEqual(trunc_div(-1, 3), 0)
        self.assertEqual(trunc_div(-4, 3), -1)

    def test_asert_schedule_and_bounds(self):
        def run(delta):
            return decode(asert_next_bits(anchor_bits=BASE, anchor_height=100,
                anchor_parent_time=1000, parent_height=100,
                parent_time=1300 + delta, spacing=300, half_life=3600,
                pow_limit=LIMIT))
        target = decode(BASE)
        self.assertEqual(run(0), target)
        self.assertEqual(run(-3600), decode(encode(target // 2)))
        self.assertEqual(run(3600), decode(encode(target * 2)))
        self.assertEqual(run(10**12), decode(encode(LIMIT)))
        self.assertEqual(run(-10**12), 1)
        sequence = [run(delta) for delta in range(-7200, 7201, 17)]
        self.assertEqual(sequence, sorted(sequence))

    def test_legacy_incident(self):
        # Operator-reported Q08C headers. Replay the existing difficulty rules.
        times = [0, 7, 7, 8, 9, 9, 10, 10, 10, 11, 12, 25, 28,
                 38, 41, 90, 153, 175]
        bits = [0x1e01a387, 0x1e068e1c, 0x1e068e1c, 0x1e01a387,
                0x1e01a387, 0x1d68e1c0, 0x1d68e1c0, 0x1d1a3870,
                0x1d1a3870, 0x1d068e1c, 0x1d068e1c, 0x1d01a387,
                0x1d01a387, 0x1c68e1c0, 0x1c68e1c0, 0x1c1a3870,
                0x1c1a3870, 0x1c068e1c]
        for i in range(3, len(bits)):
            self.assertEqual(europa_legacy_next_bits(parent_height=14200+i,
                parent_bits=bits[i-1], parent_time=times[i-1],
                retarget_reference_time=times[i-3], pow_limit=LIMIT), bits[i])
        self.assertEqual(decode(BASE) // decode(bits[-1]), 65536)


if __name__ == "__main__":
    unittest.main()
