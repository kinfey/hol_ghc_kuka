import unittest

from probe import prompts, turn_delta


class MeasurementTests(unittest.TestCase):
    def test_same_tasks_with_different_boundaries(self):
        tasks = list(prompts("lab"))
        early, stable = tasks[::2], tasks[1::2]
        resumed = list(prompts("lab", True))
        for group in (early, resumed):
            self.assertEqual([r[1:3] for r in group], [r[1:3] for r in stable])
        self.assertEqual(len({r[3] for r in early}), 3)
        self.assertEqual(len({r[3] for r in stable}), 1)
        self.assertEqual(resumed[0][-1], stable[0][-1])
        self.assertNotIn("Resolved history", resumed[1][-1])

    def test_detect_counter_reset_and_preserve_unknown(self):
        first = dict(turns=1, calls=1, input=50, output=2, read=20, write=None, api_ms=11)
        second = dict(first, turns=2, read=40, calls=2, input=120)
        delta = turn_delta(second, first, 2)
        self.assertEqual(delta["read"], 20)
        self.assertIsNone(delta["write"])
        with self.assertRaises(ValueError):
            turn_delta(dict(second, read=0), first, 2)
