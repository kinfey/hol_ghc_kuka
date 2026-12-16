import unittest

from pipeline import normalize, replay, summarize
from service import resolve


class ShiftContract(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize({"source": "sim", "seconds": "10.000"}), 10000)
        for value in ("10.00", "1e1", "-1.000", 10.0):
            self.assertIsNone(normalize({"source": "sim", "seconds": value}))
        self.assertIsNone(normalize({"source": "legacy", "ms": True}))

    def test_late_delivery(self):
        self.assertEqual(resolve([(2, 10000), (1, 9000)]), (10000, None))

    def test_equal_and_conflicting_winners(self):
        self.assertEqual(resolve([(2, 9999), (2, 9999)]), (9999, None))
        self.assertEqual(resolve([(1, 10000), (1, 9900)]), (None, "CONFLICT"))

    def test_bad_correction_never_falls_back(self):
        self.assertEqual(resolve([(3, None), (1, 9910)]), (None, "INVALID"))

    def test_shuffle_invariant(self):
        self.assertEqual(replay(417)["sha256"], replay(418)["sha256"])

    def test_nearest_rank_and_gate_boundary(self):
        rows = [dict(layout="L1", cycle=i, revision=1, source="legacy", ms=i)
                for i in range(1, 101)]
        rows[-1]["ms"] = None
        result = summarize(rows)
        self.assertEqual(result["L1"]["p95_ms"], 95)
        self.assertEqual(result["L1"]["gate"], "PASS")
        self.assertEqual(result["L2"]["gate"], "BLOCK")
        rows[-2]["ms"] = None
        self.assertEqual(summarize(rows)["L1"]["gate"], "BLOCK")

    def test_missing_identity_aborts(self):
        with self.assertRaises(ValueError):
            summarize([{"layout": "L2", "ms": 10000}])

    def test_degraded_feed(self):
        result = replay(degraded=True)
        self.assertFalse(result["publishable"])
        self.assertEqual(len(result["layouts"]["L2"]["quarantine"]), 12)
