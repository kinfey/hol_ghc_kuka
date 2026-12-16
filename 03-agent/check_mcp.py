import json
import subprocess
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
requests = [
    ("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                    "clientInfo": {"name": "lab", "version": "1"}}),
    ("notifications/initialized", {}),
    ("tools/list", {}),
    ("tools/call", {"name": "get_ticket", "arguments": {"ticket_id": "RD-417"}}),
    ("tools/call", {"name": "get_ticket", "arguments": {"ticket_id": "RD-000"}}),
    ("tools/call", {"name": "inspect_cycle", "arguments": {"layout": "L2", "cycle": 20}}),
    ("tools/call", {"name": "inspect_cycle", "arguments": {"layout": "L2", "cycle": False}}),
]
lines = []
for index, (method, params) in enumerate(requests):
    message = {"jsonrpc": "2.0", "method": method, "params": params}
    if not method.startswith("notifications/"):
        message["id"] = index
    lines.append(json.dumps(message))
result = subprocess.run([sys.executable, str(folder / "mcp_server.py")],
                        input="\n".join(lines) + "\n", text=True, capture_output=True, check=True)
responses = [json.loads(line) for line in result.stdout.splitlines()]
assert [r["id"] for r in responses] == [0, 2, 3, 4, 5, 6]
init, listing, found, missing, trace = [r["result"] for r in responses[:-1]]
assert "tools" in init["capabilities"]
assert [tool["name"] for tool in listing["tools"]] == ["get_ticket", "inspect_cycle"]
ticket = json.loads(found["content"][0]["text"])
assert not found["isError"] and ticket == json.loads((folder / "ticket.json").read_text())
assert missing["isError"]
print("backlog/get_ticket | stdio OK")
print(ticket["id"], "revision", ticket["revision"], ticket["owner"])
assert responses[-1]["error"]["code"] == -32602
rows = json.loads(trace["content"][0]["text"])
assert len(rows) == 2 and {r["revision"] for r in rows} == {1, 2}
print("backlog/inspect_cycle | L2 / 20")
for row in rows:
    print(json.dumps(row))
print("RD-000 rejected")
