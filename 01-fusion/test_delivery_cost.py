import json
import unittest

from delivery_cost import MODES, TASKS, ledger


class DeliveryCostTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(task=task, mode=mode, nano_aiu=500_000_000, answer=json.dumps(expected))
                     for task, (_, expected) in TASKS.items() for mode in MODES]

    def test_wrong_row_and_malformed_answer_still_cost_credits(self):
        self.rows[0]["answer"] = "not JSON"
        self.rows[3]["answer"] = '["OK"]'
        self.assertEqual(next(ledger(self.rows))[1:], (["handoff"], 1.5, 1.5))
        self.rows[6]["answer"] = "[]"
        self.assertIsNone(next(ledger(self.rows))[-1])

    def test_duplicate_or_missing_meter_is_not_free(self):
        with self.assertRaises(ValueError):
            list(ledger(self.rows + self.rows[:1]))
        self.rows[0]["nano_aiu"] = None
        with self.assertRaises(ValueError):
            list(ledger(self.rows))
