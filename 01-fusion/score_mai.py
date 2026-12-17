"""Regrade recorded pairs against the frozen starter, even after service.py changes."""
import json
from pathlib import Path

folder = Path(__file__).parent
cases = json.loads((folder / "cases.json").read_text())
capture = json.loads((folder / "mai-capture.json").read_text())


def starter(ms):
    try:
        return "REVIEW" if ms > 10000 else "OK"
    except TypeError:
        return "TypeError"


if __name__ == "__main__":
    print(capture["surface"])
    for run in capture["runs"]:
        wrong = []
        policy_hits = 0
        for (name, value, required), (prediction, label) in zip(cases, run["pairs"], strict=True):
            policy_hits += label == required
            if prediction != starter(value) or label != required:
                wrong.append(name)
        print(run["model"], run["prompt"], f"policy={policy_hits}/{len(cases)}",
              f"pairs={len(cases) - len(wrong)}/{len(cases)}", "misses=" + (",".join(wrong) or "-"),
              f"API={run['api_ms']}ms")
