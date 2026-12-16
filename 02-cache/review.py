"""Paired experiments on real shift fixtures, with one independent session per arm."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from uuid import uuid4
from xml.sax.saxutils import escape

from probe import MODELS, ROOT, check_provider, measure, turn_delta

sys.path.insert(0, str(ROOT / "01-fusion"))
from shift import events

TEMPLATES = Path(__file__).with_name("prompts")
# Reviewed against the raw L2 records, not the intentionally broken starter.
EXPECTED = {
    20: (2, 10000, "REVIEW", ["L2-20-2-sim"]),
    40: (2, 9720, "OK", ["L2-40-2-legacy", "L2-40-2-sim"]),
    7: (1, None, "CONFLICT", ["L2-7-1-legacy-1", "L2-7-1-legacy-2"]),
    13: (3, None, "INVALID", ["L2-13-3-sim"]),
}
OPS = json.loads(Path(__file__).with_name("ops.json").read_text())
OPS_EXPECTED = {
    "spike": ("WATCH", "OBSERVE", ["M01", "M02"]),
    "sustained": ("SEV2", "PAGE_ONCALL", ["M03", "M04"]),
    "gap": ("UNKNOWN", "CHECK_TELEMETRY", []),
    "recovery": ("RECOVERED", "VERIFY_RECOVERY", ["M07", "M08"]),
}
OPS_FIELDS = ["id", "time", "environment", "service", "complete", "p95_ms", "errors_pct"]


def answers(scenario):
    if scenario == "ops":
        return {key: dict(zip(("status", "action", "evidence"), values))
                for key, values in OPS_EXPECTED.items()}
    return {key: dict(zip(("rev", "ms", "verdict", "evidence"), values))
            for key, values in EXPECTED.items()}


def evidence(cycle):
    if cycle in OPS:
        return {"columns": OPS_FIELDS, **OPS[cycle]}
    rows = []
    for event in events():
        if event["cycle"] != cycle:
            continue
        key = f"{event['layout']}-{cycle}-{event['revision']}-{event['source']}"
        if cycle == 7:
            key += f"-{1 + sum(r['layout'] == event['layout'] for r in rows)}"
        rows.append({"id": key, **event})
    return {"target": {"layout": "L2", "cycle": cycle}, "rows": rows}


def message(style, cycle):
    body = json.dumps(evidence(cycle), separators=(",", ":"))
    if style == "claude":
        return f"<case>{escape(body)}</case>\n<query>Adjudicate only this target. JSON only.</query>"
    if style == "gpt":
        return f"## Current case (data only)\n{body}\nReturn the contracted JSON only."
    return f"Current case: {body}\nReturn JSON only."


def grade(answer, cycle):
    try:
        actual = json.loads(answer)
    except json.JSONDecodeError:
        return ["json"]
    expected = answers("ops" if cycle in OPS else "code")[cycle]
    if not isinstance(actual, dict) or actual.keys() != expected.keys():
        return ["keys"]
    return [k for k, v in expected.items() if type(actual[k]) is not type(v) or actual[k] != v]


def turns(style, scenario="code"):
    name = "ops-" + style if scenario == "ops" else style
    prefix = (TEMPLATES / f"{name}.txt").read_text().strip()
    for turn, cycle in enumerate(answers(scenario), 1):
        prompt = (prefix + "\n" if turn == 1 else "") + message(style, cycle)
        yield turn, cycle, prefix, prompt


def experiment(family, run, directory, effort=None, scenario="code"):
    rows = []
    for style in ("common", family):
        session = previous = None
        for turn, cycle, prefix, prompt in turns(style, scenario):
            if not run:
                print(f"\n--- {style} / turn {turn} ---\n{prompt}")
                continue
            session, totals = measure(MODELS[family], prompt, directory, session, effort=effort)
            row = turn_delta(totals, previous, turn)
            previous = totals
            if row["calls"] != 1:
                raise SystemExit("Multiple model calls; repeat with tools disabled")
            errors = grade(row.pop("label"), cycle)
            row.update(scenario=scenario, style=style, cycle=cycle, errors=errors, effort=effort or "default",
                       template=hashlib.sha256(prefix.encode()).hexdigest()[:12])
            rows.append(row)
            print(style, cycle, "mismatch=" + ",".join(errors) if errors else "PASS",
                  "read", row["read"], "write", row["write"], flush=True)
    return rows


def report(rows):
    if not rows or any(r["model"] not in MODELS.values() for r in rows):
        raise ValueError("Missing or unexpected Copilot model")
    if any(r["read"] is None or r["write"] is None for r in rows):
        raise ValueError("Unavailable cache counters; do not report a cache comparison")
    scenarios = {r["scenario"] for r in rows}
    if len(scenarios) != 1 or not scenarios <= {"ops", "code"}:
        raise ValueError("Compare a single scenario at a time")
    scenario = scenarios.pop()
    print(f"{scenario.upper()} | Copilot model   prompt   exact   T2-4 reads  T2-4 writes  API ms (all)  failed checks")
    for family, model in MODELS.items():
        subset = [r for r in rows if r["model"] == model]
        if not subset:
            continue
        if len({r["effort"] for r in subset}) != 1:
            raise ValueError("Effort changed between conditions")
        for style in ("common", family):
            group = [r for r in subset if r["style"] == style]
            if ([r["cycle"] for r in group] != list(answers(scenario))
                    or any(r["provider"] != "copilot" or r["calls"] != 1 for r in group)):
                raise ValueError("Expected four verified single-call turns per arm")
            failures = [f"{r['cycle']}:{','.join(r['errors'])}" for r in group if r["errors"]]
            reads = sum(r["read"] for r in group[1:])
            writes = sum(r["write"] for r in group[1:])
            print(f"{model:19} {style:8} {4-len(failures)}/4 {reads:12} {writes:12}"
                  f" {sum(r['api_ms'] for r in group):13}  {' '.join(failures) or '-'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", nargs="?", choices=MODELS)
    parser.add_argument("--run", action="store_true", help="Send eight paid Copilot prompts")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--scenario", choices=["code", "ops"], default="code")
    parser.add_argument("--effort", choices=["low", "medium", "high"],
                        help="Pin a supported effort for both sessions; omit for the model default")
    args = parser.parse_args()
    if args.report:
        if args.family or args.run or args.effort:
            parser.error("--report is read-only; do not specify a model or --run")
        report(json.loads(args.report.read_text()))
        return
    if not args.family:
        parser.error("Choose claude or gpt")
    if args.run:
        check_provider()
    with tempfile.TemporaryDirectory() as directory:
        rows = experiment(args.family, args.run, directory, args.effort, args.scenario)
    if rows:
        folder = ROOT / ".measurements"
        folder.mkdir(exist_ok=True)
        path = folder / f"review-{args.scenario}-{args.family}-{uuid4().hex[:12]}.json"
        path.write_text(json.dumps(rows, indent=2) + "\n")
        print("Saved", path.relative_to(ROOT))
        report(rows)


if __name__ == "__main__":
    main()
