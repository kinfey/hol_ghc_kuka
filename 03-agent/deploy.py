"""Stage a tested snapshot of the reporting function as a static JSON API."""
import argparse
import importlib.util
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
args = parser.parse_args()
stage = root / ".stage"
stage.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=root) as temp:
    snapshot = Path(temp)
    for name in ("service.py", "test_service.py"):
        (snapshot / name).write_bytes((folder / name).read_bytes())
    subprocess.run([sys.executable, "-m", "unittest", "-v", "test_service"],
                   cwd=snapshot, check=True)
    spec = importlib.util.spec_from_file_location("candidate", snapshot / "service.py")
    candidate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(candidate)
    cases = json.loads((root / "01-fusion/cases.json").read_text())
    report = {name: candidate.classify(ms) for name, ms, _ in cases}
    if report != {name: expected for name, _, expected in cases}:
        raise SystemExit("Contract mismatch")
    output = snapshot / "report.json"
    output.write_text(json.dumps(report) + "\n")
    output.replace(stage / "report.json")

handler = partial(SimpleHTTPRequestHandler, directory=str(stage))
with HTTPServer(("127.0.0.1", 8417), handler) as server:
    print("RD-417 staged at http://127.0.0.1:8417/report.json", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
