def check(ticket_id, draft, result):
    if not result or result.get("id") != ticket_id:
        return "UNVERIFIED"
    revision = result.get("revision")
    if type(revision) is not int or revision < draft:
        return "UNVERIFIED"
    return "CURRENT" if revision == draft else "STALE"


# Mock MCP results, not a connection to a live ticket system.
for result in [None, {"id": "DOC-12", "revision": 3}, {"id": "DOC-13", "revision": 3}]:
    print(result, "->", check("DOC-12", 2, result))
