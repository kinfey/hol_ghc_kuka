"""Reprice recorded Copilot CLI counters at Dec 2026 default USD rates per million."""
import json
from pathlib import Path

RATES = {
    "claude-haiku-5.5": (.10, .01, .125, .50),
    "gpt-5.6-luna": (.20, .02, .25, 1.20),
}


def breakdown(rows, rates):
    counts = [sum(r[key] for r in rows) for key in ("input", "read", "write", "output")]
    counts[0] -= counts[1] + counts[2]
    if not rows or min(counts) < 0:
        raise ValueError("Missing sample or inconsistent input counters")
    return counts, sum(n * price for n, price in zip(counts, rates)) / 1000


def batches():
    for sample in ("copilot", "ops"):
        rows = json.loads(Path(__file__).with_name(f"{sample}-2026-12-16.json").read_text())
        for model, rates in RATES.items():
            arms = ("stable", "resume") if sample == "copilot" else ("common", model.split("-")[0])
            for arm in arms:
                group = [r for r in rows if r["model"] == model and r.get("case") != "B"
                         and r.get("arm", r.get("style")) == arm]
                counts, cost = breakdown(group, rates)
                passed = sum(r["label"] == {"D": "QUARANTINE", "A": "OK"}[r["case"]]
                             if sample == "copilot" else not r["errors"] for r in group)
                yield model, arm, counts, cost, passed, cost / passed if passed else None


if __name__ == "__main__":
    print("model arm [ordinary, read, write, output] USD/1000-batches passed USD/1000-accepted")
    for row in batches():
        print(*row)
