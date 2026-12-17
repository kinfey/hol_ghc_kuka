"""Replay the source question offline, or collect nine billable CLI sessions."""
import argparse
import json
import statistics
import subprocess
import tempfile
import time
from pathlib import Path
from score_mai import capture, cases, starter

ROOT = Path(__file__).resolve().parent
PROMPT = capture["prefix"]["source"] + capture["suffix"]
MODES = ("mai-code-2-flash", "mai-code-2", "fusion")


def collect(mode, prompt=PROMPT):
    with tempfile.TemporaryDirectory() as directory:
        stats = Path(directory) / "usage.json"
        start = time.monotonic()
        result = subprocess.run([
            "copilot", "--model", mode, "--usage-output-file", str(stats),
            "--output-format", "json", "--no-custom-instructions", "--disable-builtin-mcps",
            "--available-tools", "--no-ask-user", "--sync-session=off", "-p", prompt,
        ], cwd=directory, capture_output=True, text=True, check=True, timeout=120)
        elapsed = round((time.monotonic() - start) * 1000)
        usage = json.loads(stats.read_text())
    events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    messages = [e["data"] for e in events if e["type"] == "assistant.message"]
    selected = next(e["data"]["selectedModel"] for e in events if e["type"] == "session.start")
    models = usage["modelMetrics"]
    if (events[-1]["type"] != "result" or usage["totalUserRequests"] != 1 or not messages
            or any(m.get("providerId") != "copilot" or m.get("toolRequests") for m in messages)
            or (mode == "fusion" and (selected != "auto" or not any(
                e["type"] == "session.auto_mode_resolved" for e in events)))
            or (mode != "fusion" and (selected != mode or set(models) != {mode}))):
        raise ValueError(f"Unexpected route, tool use or incomplete session: {mode}")
    if usage.get("aiCreditsStatus") != "complete" or usage.get("totalNanoAiu") is None:
        raise ValueError("Incomplete AI credit meter; do not treat missing costs as zero")
    return dict(mode=mode, models=list(models), calls=sum(m["requests"]["count"] for m in models.values()),
                nano_aiu=usage["totalNanoAiu"], tokens={k: v["tokenCount"] for k, v in usage["tokenDetails"].items()},
                api_ms=usage["totalApiDurationMs"], wall_ms=elapsed,
                answer=messages[-1]["content"].strip())


def summary(rows):
    expected = [[starter(value), label] for _, value, label in cases]
    for mode in MODES:
        group = [r for r in rows if r["mode"] == mode]
        if len(group) != 3:
            raise ValueError(f"Expected three sessions for {mode}")
        scores = []
        for row in group:
            try:
                pairs = json.loads(row["answer"])
            except json.JSONDecodeError:
                pairs = None
            scores.append(sum(a == b for a, b in zip(pairs, expected))
                          if isinstance(pairs, list) and len(pairs) == len(expected) else 0)
        yield mode, scores, *(statistics.median(r[field] for r in group)
                              for field in ("wall_ms", "api_ms"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, help="New output file for nine paid Copilot requests")
    args = parser.parse_args()
    if args.run:
        with args.run.open("x") as out:
            for i in range(3):
                for mode in MODES[i:] + MODES[:i]:
                    print(json.dumps(collect(mode)), file=out, flush=True)
    for record in summary([json.loads(line) for line in
                           (args.run or ROOT / "benchmark.jsonl").read_text().splitlines()]):
        print(*record)
