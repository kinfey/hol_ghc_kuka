"""Verify transport, contract, and the exact approved aggregate, not only status 200."""
import json
from pathlib import Path
from urllib.request import urlopen

expected = json.loads(Path(__file__).with_name("expected.json").read_text())
with urlopen("http://127.0.0.1:8417/report.json", timeout=4) as response:
    if response.status != 200 or response.headers.get_content_type() != "application/json":
        raise SystemExit("Unexpected HTTP status or content type")
    actual = json.load(response)
if actual != expected:
    raise SystemExit("Published shift does not match RD-417 baseline")
print("HTTP 200 | RD-417 |", actual["events"], "events |", actual["sha256"][:12])
for layout, row in actual["layouts"].items():
    print(layout, row["gate"], "valid", row["valid"], "review", row["review"],
          "p95_ms", row["p95_ms"], "quarantined", len(row["quarantine"]))
