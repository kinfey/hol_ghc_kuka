"""Compare qualified Copilot calls; the first case primes each arm."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from probe import CASES, MODELS

parser = argparse.ArgumentParser()
parser.add_argument("files", type=Path, nargs="+")
args = parser.parse_args()
groups = defaultdict(list)
for path in args.files:
    for row in json.loads(path.read_text()):
        if (row["provider"] != "copilot" or row["model"] not in MODELS.values()
                or row["calls"] != 1 or row["arm"] not in ("early", "stable", "resume")):
            parser.error("Expected one verified GitHub Copilot call per row")
        groups[row["model"], row["arm"]].append(row)

print("Copilot model       arm      B read    D read    A read    D+A write    D+A API ms")
for model in sorted({model for model, _ in groups}):
    for arm in ("early", "stable", "resume"):
        rows = groups[model, arm]
        if [(r["case"], r["label"]) for r in rows] != [(c, label) for c, _, label in CASES]:
            parser.error(f"{model}/{arm}: require exactly one correct B, D, A sequence")
        if any(r["read"] is None or r["write"] is None for r in rows):
            parser.error("Missing cache counters; not equivalent to zero")
        reads = " ".join(f"{r['read']:9}" for r in rows)
        writes = sum(r["write"] for r in rows[1:])
        elapsed = sum(r["api_ms"] for r in rows[1:])
        print(f"{model:19} {arm:6} {reads} {writes:12} {elapsed:13}")
