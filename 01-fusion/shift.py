"""Deterministic synthetic adapter feeds, not an iiQWorks.Sim file format."""
from random import Random


def events(seed=417, degraded=False):
    rows = []
    for layout, offset in (("L1", 0), ("L2", 65)):
        for cycle in range(1, 1001):
            ms = 9500 + (cycle * 37) % 600 + offset
            key = {"layout": layout, "cycle": cycle}
            rows.append(dict(key, revision=1, source="legacy", ms=ms))
            if cycle % 20 == 0:
                corrected = 10000 if cycle == 20 else ms - 125
                rows.append(dict(key, revision=2, source="sim",
                                 seconds=f"{corrected // 1000}.{corrected % 1000:03}"))
                if cycle % 40 == 0:
                    rows.append(dict(key, revision=2, source="legacy", ms=corrected))
            if cycle == 7:
                rows.append(dict(key, revision=1, source="legacy", ms=ms + 1))
            if cycle == 13 or (degraded and layout == "L2" and 100 <= cycle < 110):
                rows.append(dict(key, revision=3, source="sim", seconds="10.00"))
    Random(seed).shuffle(rows)
    return rows
