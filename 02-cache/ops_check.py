"""Replay the synthetic OPS-417 snapshots. Never contact a live service."""
from datetime import datetime, timedelta
import json
from pathlib import Path


def classify(snapshot):
    # All samples in this fixture belong to one day and one time zone.
    rows = sorted((row for row in snapshot["minutes"]
                   if row[2:5] == ["prod", "report-api", True]), key=lambda row: row[1])[-2:]
    times = [datetime.strptime(row[1], "%H:%M") for row in rows]
    if (len(rows) != 2 or times[1] - times[0] != timedelta(minutes=1)
            or any(None in row[5:7] for row in rows)):
        return {"status": "UNKNOWN", "action": "CHECK_TELEMETRY", "evidence": []}
    bad = sum(row[5] >= 800 or row[6] >= 2 for row in rows)
    if bad == 2:
        status, action = "SEV2", "PAGE_ONCALL"
    elif bad == 1:
        status, action = "WATCH", "OBSERVE"
    elif snapshot["incident_open"]:
        status, action = "RECOVERED", "VERIFY_RECOVERY"
    else:
        status, action = "OK", "OBSERVE"
    return {"status": status, "action": action, "evidence": [row[0] for row in rows]}


if __name__ == "__main__":
    for case, snapshot in json.loads(Path(__file__).with_name("ops.json").read_text()).items():
        print(case, json.dumps(classify(snapshot)))
