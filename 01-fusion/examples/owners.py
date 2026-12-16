import csv
import sys

tasks = [("smoke test", "QA", "Friday"), ("release notes", None, "Monday")]
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["task", "owner", "due"])
for task, owner, due in tasks:
    writer.writerow([task, owner or "UNASSIGNED", due])
