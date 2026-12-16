"""Compare the two delivery orders and the source outage against the approved shift."""
import json
from pathlib import Path

from pipeline import replay

expected = json.loads(Path(__file__).with_name("expected.json").read_text())
print("feed       events  layout  valid  review  p95_ms  isolated  gate   digest")
for seed, degraded in [(417, False), (418, False), (417, True)]:
    report = replay(seed, degraded)
    for layout, row in report["layouts"].items():
        name = "degraded" if degraded else str(seed)
        print(f"{name:10} {report['events']:6}  {layout:6}  {row['valid']:5}  "
              f"{row['review']:6}  {row['p95_ms']:6}  {len(row['quarantine']):8}  "
              f"{row['gate']:5}  {report['sha256'][:10]}")
    if not degraded:
        print("  baseline:", "MATCH" if report == expected else "MISMATCH")
