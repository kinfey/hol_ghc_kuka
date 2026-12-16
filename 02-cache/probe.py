"""Measure two prompt layouts with GitHub Copilot's own per-model accounting."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
MODELS = {"claude": "claude-haiku-5.5", "gpt": "gpt-5.6-luna"}
CASES = [
    ("B", "L2 | r1 9950 ms | r2 10.000 s", "REVIEW"),
    ("D", "L1 | r1 9870 ms | r2 9900 ms | r2 9910 ms", "QUARANTINE"),
    ("A", "L1 | r2 9999 ms | r1 10100 ms", "OK"),
]


def context():
    policy = json.loads((ROOT / "03-agent/ticket.json").read_text())
    # Fixed stratified audit trail: the same cycle can appear in two layouts.
    history = []
    for i in range(96):
        ms = 9700 + i * 37 % 600
        history.append(f"L{1+i%2} weld-{i:03} r1={ms+90}ms r2={ms//1000}.{ms%1000:03}s "
                       f"normalized={ms}ms label={'REVIEW' if ms >= 10000 else 'OK'}")
    return ("Classify only the FINAL trace for the synthetic KUKA spot-welding report. "
            "r2 supersedes r1; discard all lower revisions before comparing values. "
            "Use the highest revision. Conflicting normalized values at that revision mean QUARANTINE. "
            "Reply with exactly one word: OK, REVIEW or QUARANTINE. No tools or prose.\n"
            + json.dumps(policy, sort_keys=True) + "\nResolved history, not the query:\n"
            + "\n".join(history))


def prompts(run, sequence=False):
    shared = context()
    for case, trace, expected in CASES:
        if sequence:
            prefix = f"batch={run}\n{shared}"
            tail = f"FINAL trace={case}: {trace}"
            message = (f"{prefix}\n{tail}" if case == "B" else
                       f"Same rules, new trace. Only the label. {tail}")
            yield "resume", case, expected, prefix, message
            continue
        for arm in ("early", "stable"):
            tag = f"batch={run} trace={case}"
            prefix = f"{tag}\n{shared}" if arm == "early" else f"batch={run}\n{shared}"
            tail = f"FINAL trace={case}: {trace}" if arm == "stable" else f"FINAL: {trace}"
            yield arm, case, expected, prefix, f"{prefix}\n{tail}"


def check_provider():
    if any(key.startswith("COPILOT_PROVIDER") or key == "COPILOT_OFFLINE" for key in os.environ):
        raise SystemExit("Use GitHub Copilot, not a provider override or offline mode")


def measure(model, prompt, directory, session=None, *, effort=None):
    stats = Path(directory) / "usage.json"
    stats.unlink(missing_ok=True)
    command = ["copilot", "--model", model, "--usage-output-file", str(stats),
               "--output-format", "json", "--no-custom-instructions", "--disable-builtin-mcps",
               "--available-tools", "--no-ask-user", "--sync-session=off", "-p", prompt]
    if session:
        command.extend(["--resume", session])
    if effort:
        command.extend(["--reasoning-effort", effort])
    result = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=120)
    if result.returncode or not stats.is_file():
        raise SystemExit(f"Copilot failed for {model}; check sign-in, policy and --usage-output-file. "
                         + result.stderr[:240])
    events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    messages = [event["data"] for event in events if event["type"] == "assistant.message"]
    if not messages or any(m.get("providerId") != "copilot" or m.get("model") != model
                           or m.get("toolRequests") for m in messages):
        raise SystemExit("Unverified Copilot route, model switch or tool call; discard this run.")
    metrics = json.loads(stats.read_text())
    if set(metrics["modelMetrics"]) != {model}:
        raise SystemExit("Unexpected model mix; discard this run.")
    record = metrics["modelMetrics"][model]
    usage = record["usage"]
    final = events[-1]
    if final["type"] != "result" or (session and final["sessionId"] != session):
        raise SystemExit("Unexpected session boundary")
    return final["sessionId"], {
        "model": model, "provider": "copilot", "calls": record["requests"]["count"],
        "read": usage.get("cacheReadTokens"), "write": usage.get("cacheWriteTokens"),
        "input": usage["inputTokens"], "output": usage["outputTokens"],
        "api_ms": metrics["totalApiDurationMs"], "turns": metrics["totalUserRequests"],
        "label": messages[-1]["content"].strip(),
    }


def turn_delta(now, previous, turn):
    if now["turns"] != turn:
        raise ValueError("Expected cumulative session statistics; check Copilot version")
    row = now.copy()
    if previous:
        for key in ("calls", "read", "write", "input", "output", "api_ms"):
            if now[key] is None or previous[key] is None:
                row[key] = None
            else:
                row[key] -= previous[key]
                if row[key] < 0:
                    raise ValueError(f"Counter reset: {key}")
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=MODELS)
    parser.add_argument("--run", action="store_true", help="Send billable Copilot prompts")
    parser.add_argument("--sequence", action="store_true", help="One 3-turn session instead of 6 fresh sessions")
    args = parser.parse_args()
    model = MODELS[args.family]
    if args.run:
        check_provider()
    run = uuid4().hex[:12]
    rows = []
    session = previous = None
    print(model, "LIVE / GitHub Copilot" if args.run else "PLAN ONLY / no metrics")
    with tempfile.TemporaryDirectory() as directory:
        for arm, case, expected, prefix, prompt in prompts(run, args.sequence):
            digest = hashlib.sha256(prefix.encode()).hexdigest()[:10]
            print(f"{arm:6} {case} {digest}", end=" ", flush=True)
            if not args.run:
                print("expected:", expected)
                continue
            sid, totals = measure(model, prompt, directory, session)
            row = turn_delta(totals, previous, len(rows) + 1 if args.sequence else 1)
            if args.sequence:
                session, previous = sid, totals
            valid = row["label"] == expected and row["calls"] == 1
            print(f"read={row['read']} write={row['write']} api_ms={row['api_ms']}",
                  expected if valid else f"INVALID expected={expected} calls={row['calls']}", flush=True)
            if not valid:
                raise SystemExit("Wrong answer or extra calls; do not compare this batch.")
            rows.append(dict(arm=arm, case=case, prefix=digest, **row))
    if rows:
        folder = ROOT / ".measurements"
        folder.mkdir(exist_ok=True)
        path = folder / f"{args.family}-{run}.json"
        path.write_text(json.dumps(rows, indent=2) + "\n")
        print("Saved", path.relative_to(ROOT))
        if any(row["read"] is None for row in rows):
            raise SystemExit("Read counters unavailable. Do not infer hits from timing.")
        for arm in (("resume",) if args.sequence else ("early", "stable")):
            reads = sum(r["read"] for r in rows if r["arm"] == arm and r["case"] != "B")
            print(f"{arm} D+A cache reads: {reads}")


if __name__ == "__main__":
    main()
