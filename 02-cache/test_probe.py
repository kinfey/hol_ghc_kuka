import json
import unittest

from probe import prompts, turn_delta
from review import OPS, answers, evidence, grade, message, turns
from ops_check import classify


class MeasurementTests(unittest.TestCase):
    def test_equal_winners_require_both_sources(self):
        good = ('{"rev":2,"ms":9720,"verdict":"OK",'
                '"evidence":["L2-40-2-legacy","L2-40-2-sim"]}')
        self.assertEqual(grade(good, 40), [])
        self.assertEqual(grade(good.replace("L2-40-2-sim", "L1-40-2-sim"), 40), ["evidence"])
        self.assertEqual(grade(good.replace("9720", "9720.0"), 40), ["ms"])
        self.assertEqual(grade("```json\n" + good + "\n```", 40), ["json"])

    def test_invalid_winner_never_restores_the_previous_value(self):
        self.assertEqual(grade('{"rev":3,"ms":10046,"verdict":"INVALID",'
                               '"evidence":["L2-13-3-sim"]}', 13), ["ms"])

    def test_same_evidence_in_every_prompt(self):
        for cycle in (20, 40, 7, 13, "spike", "sustained", "gap", "recovery"):
            data = json.dumps(evidence(cycle), separators=(",", ":"))
            for style in ("common", "claude", "gpt"):
                self.assertIn(data, message(style, cycle))

    def test_gap_cannot_be_filled_by_another_service(self):
        self.assertEqual(grade('{"status":"UNKNOWN","action":"CHECK_TELEMETRY",'
                               '"evidence":[]}', "gap"), [])
        self.assertEqual(grade('{"status":"SEV2","action":"PAGE_ONCALL",'
                               '"evidence":["OTHER","M06"]}', "gap"),
                         ["status", "action", "evidence"])

    def test_runbook_replay(self):
        for case, snapshot in OPS.items():
            self.assertEqual(classify(snapshot), answers("ops")[case])

    def test_missing_metric_overrides_recovery(self):
        for index in (5, 6):
            rows = [row.copy() for row in OPS["recovery"]["minutes"]]
            rows[1][index] = None
            self.assertEqual(classify({"minutes": rows, "incident_open": True}),
                             answers("ops")["gap"])

    def test_new_session_per_scenario_and_append_only_followups(self):
        for style in ("claude", "gpt", "common"):
            for scenario in ("ops", "code"):
                first, *later = turns(style, scenario)
                self.assertIn(first[2], first[3])
                self.assertEqual(len(later), 3)
                for _, case, prefix, prompt in later:
                    self.assertNotIn(prefix, prompt)
                    self.assertEqual(prompt, message(style, case))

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
