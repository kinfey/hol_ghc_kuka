"""Replay a bounded shift; keep replay ordering and publication policy independent."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

from service import classify, resolve

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "01-fusion"))
from shift import events


def normalize(row):
    if row.get("source") == "legacy":
        value = row.get("ms")
        return value if type(value) is int and value >= 0 else None
    seconds = row.get("seconds")
    if row.get("source") == "sim" and isinstance(seconds, str) and re.fullmatch(
            r"[0-9]{1,9}\.[0-9]{3}", seconds):
        return int(seconds.replace(".", ""))
    return None


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        if (row.get("layout") not in ("L1", "L2") or type(row.get("cycle")) is not int
                or row["cycle"] <= 0 or type(row.get("revision")) is not int or row["revision"] < 1):
            raise ValueError("Unkeyed or unversioned event: reject the batch")
        groups[row["layout"], row["cycle"]].append((row["revision"], normalize(row)))

    layouts = {}
    for layout in ("L1", "L2"):
        samples, quarantine = [], []
        counts = Counter()
        for (name, cycle), versions in sorted(groups.items()):
            if name != layout:
                continue
            ms, reason = resolve(versions)
            if reason:
                quarantine.append({"cycle": cycle, "reason": reason})
            else:
                samples.append(ms)
                counts[classify(ms)] += 1
        samples.sort()
        total = len(samples) + len(quarantine)
        layouts[layout] = {
            "cycles": total, "valid": len(samples), "review": counts["REVIEW"],
            "p95_ms": samples[(95 * len(samples) + 99) // 100 - 1] if samples else None,
            "quarantine": quarantine,
            "gate": "PASS" if samples and 100 * len(quarantine) <= total else "BLOCK",
        }
    return layouts


def replay(seed=417, degraded=False):
    rows = events(seed, degraded)
    layouts = summarize(rows)
    digest = hashlib.sha256(json.dumps(layouts, sort_keys=True).encode()).hexdigest()
    return {"events": len(rows), "layouts": layouts, "sha256": digest,
            "publishable": all(record["gate"] == "PASS" for record in layouts.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=417)
    parser.add_argument("--degraded", action="store_true")
    args = parser.parse_args()
    print(json.dumps(replay(args.seed, args.degraded), indent=2))
