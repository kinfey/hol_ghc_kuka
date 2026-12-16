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
assert [r["id"] for r in responses] == [0, 2, 3, 4]
init, listing, found, missing = [r["result"] for r in responses]
assert "tools" in init["capabilities"]
assert [tool["name"] for tool in listing["tools"]] == ["get_ticket"]
ticket = json.loads(found["content"][0]["text"])
assert not found["isError"] and ticket == json.loads((folder / "ticket.json").read_text())
assert missing["isError"]
print("backlog/get_ticket | stdio OK")
print(json.dumps(ticket, indent=2))
print("RD-000 rejected")
