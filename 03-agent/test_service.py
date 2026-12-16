import json
import unittest
from pathlib import Path

from service import classify

cases = Path(__file__).resolve().parents[1] / "01-fusion" / "cases.json"


class Contract(unittest.TestCase):
    def test_cases(self):
        for name, ms, expected in json.loads(cases.read_text()):
            with self.subTest(case=name):
                self.assertEqual(classify(ms), expected)

    def test_zero(self):
        self.assertEqual(classify(0), "OK")
