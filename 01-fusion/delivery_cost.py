"""Offline cost per accepted artifact. --run FILE starts nine paid CLI sessions."""
import argparse
import json
from pathlib import Path

from benchmark import MODES, PROMPT, ROOT, cases, collect, starter

TASKS = {
    "source": (PROMPT, [[starter(ms), label] for _, ms, label in cases]),
    "replay": ("""No tools. RD-417 simulation report. For each independent group of
[revision,value] pairs keep only the highest revision. JSON integers are nonnegative
milliseconds; strings are seconds and must match digits, dot, exactly 3 digits.
Other values including booleans are invalid. Any invalid winner => INVALID, even
when tied with a valid winner. Different normalized winners => CONFLICT.
Otherwise return REVIEW at >=10000 ms, OK below. Return ONLY a JSON array of labels.
[[[2,"10.000"],[1,9705]],[[3,9999],[3,"9.999"]],[[2,10000],[2,"9.999"]],
[[1,9999],[2,"10.00"]],[[4,true],[4,10001]],[[1,null],[3,0]],
[[2,"0.010"],[2,10]],[[1,10000],[3,9999],[2,10001]]]""",
               ["REVIEW", "OK", "CONFLICT", "INVALID", "INVALID", "OK", "OK", "OK"]),
    "handoff": ((ROOT.parent / "03-agent/handoff.txt").read_text().strip(),
                ["TICKET", "RETEST", "REPLAY", "BLOCK", "HUMAN", "HUMAN"]),
}


def ledger(rows):
    index = {(r["task"], r["mode"]): r for r in rows}
    if len(index) != len(rows) or set(index) != {(t, m) for t in TASKS for m in MODES}:
        raise ValueError("Need exactly one metered response per task and mode")
    for mode in MODES:
        total = 0
        accepted = []
        for task, (_, expected) in TASKS.items():
            row = index[task, mode]
            if type(row["nano_aiu"]) is not int or row["nano_aiu"] < 0:
                raise ValueError("Invalid credit meter")
            total += row["nano_aiu"]
            try:
                answer = json.loads(row["answer"])
            except json.JSONDecodeError:
                answer = None
            if answer == expected:
                accepted.append(task)
        yield mode, accepted, total / 1e9, total / 1e9 / len(accepted) if accepted else None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path)
    args = parser.parse_args()
    if args.run:
        with args.run.open("x") as out:
            for i, (task, (prompt, _)) in enumerate(TASKS.items()):
                for mode in MODES[i:] + MODES[:i]:
                    print(json.dumps(dict(task=task, **collect(mode, prompt))), file=out, flush=True)
    for record in ledger([json.loads(line) for line in
                          (args.run or ROOT / "delivery.jsonl").read_text().splitlines()]):
        print(*record)
