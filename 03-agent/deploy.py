"""Stage a tested snapshot of the reporting function as a static JSON API."""
import argparse
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import sys
import tempfile

folder = Path(__file__).resolve().parent
root = folder.parent
parser = argparse.ArgumentParser()
parser.add_argument("--approve", required=True, choices=["RD-417"])
parser.add_argument("--degraded", action="store_true")
parser.add_argument("--check-only", action="store_true")
args = parser.parse_args()
stage = root / ".stage"
stage.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=root) as temp:
    snapshot = Path(temp)
    for name in ("service.py", "test_service.py", "pipeline.py", "test_pipeline.py"):
        (snapshot / name).write_bytes((folder / name).read_bytes())
    if subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=snapshot).returncode:
        raise SystemExit("BLOCK: candidate failed regression tests")
    command = [sys.executable, "pipeline.py"]
    if args.degraded:
        command.append("--degraded")
    report = json.loads(subprocess.check_output(command, cwd=snapshot))
    if not report["publishable"]:
        raise SystemExit("BLOCK: empty layout or quarantine above 1%; previous report unchanged")
    if report != json.loads((folder / "expected.json").read_text()):
        raise SystemExit("BLOCK: shift output differs from reviewed baseline")
    if args.check_only:
        print("PASS: verified snapshot, no publication")
        sys.exit(0)
    output = snapshot / "report.json"
    output.write_text(json.dumps(report, indent=2) + "\n")
    handler = partial(SimpleHTTPRequestHandler, directory=str(stage))
    with HTTPServer(("127.0.0.1", 8417), handler) as server:
        output.replace(stage / "report.json")
        print("RD-417 staged at http://127.0.0.1:8417/report.json", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
