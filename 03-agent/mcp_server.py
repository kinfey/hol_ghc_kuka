"""Small, read-only MCP stdio server for the workshop. No external packages."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "01-fusion"))
from shift import events

ticket = json.loads(Path(__file__).with_name("ticket.json").read_text())
tool = {
    "name": "get_ticket",
    "description": "Read one fictional reporting ticket by exact ID.",
    "inputSchema": {
        "type": "object", "required": ["ticket_id"], "additionalProperties": False,
        "properties": {"ticket_id": {"type": "string"}},
    },
}
trace_tool = {
    "name": "inspect_cycle",
    "description": "Read raw synthetic shift arrivals for one layout and cycle.",
    "inputSchema": {
        "type": "object", "required": ["layout", "cycle"], "additionalProperties": False,
        "properties": {"layout": {"enum": ["L1", "L2"], "type": "string"},
                       "cycle": {"type": "integer", "minimum": 1, "maximum": 1000}},
    },
}


def dispatch(method, params):
    if method == "initialize":
        return {"result": {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}},
                           "serverInfo": {"name": "backlog", "version": "1.0.0"}}}
    if method == "ping":
        return {"result": {}}
    if method == "tools/list":
        return {"result": {"tools": [tool, trace_tool]}}
    if method == "tools/call":
        if isinstance(params, dict) and params.get("name") == "inspect_cycle":
            args = params.get("arguments")
            if (not isinstance(args, dict) or set(args) != {"layout", "cycle"}
                    or args["layout"] not in ("L1", "L2") or type(args["cycle"]) is not int
                    or not 1 <= args["cycle"] <= 1000):
                return {"error": {"code": -32602, "message": "Invalid cycle or layout"}}
            matches = [r for r in events() if r["layout"] == args["layout"] and r["cycle"] == args["cycle"]]
            return {"result": {"content": [{"type": "text", "text": json.dumps(matches)}]}}
        if not isinstance(params, dict) or params.get("name") != tool["name"]:
            return {"error": {"code": -32602, "message": "Expected get_ticket"}}
        found = params.get("arguments") == {"ticket_id": ticket["id"]}
        text = json.dumps(ticket) if found else "Unknown ticket or invalid arguments"
        return {"result": {"isError": not found, "content": [{"type": "text", "text": text}]}}
    return {"error": {"code": -32601, "message": "Method not found"}}


if __name__ == "__main__":
    for line in sys.stdin:
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            reply = {"id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or "method" not in request:
                reply = {"id": None, "error": {"code": -32600, "message": "Invalid Request"}}
            elif "id" not in request:
                continue
            else:
                reply = {"id": request["id"], **dispatch(request["method"], request.get("params", {}))}
        print(json.dumps({"jsonrpc": "2.0", **reply}), flush=True)
