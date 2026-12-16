import json


def triage(service, confirmed):
    if not service:
        return {"status": "NEED_INFO", "missing_field": "service"}
    return {"status": "P1" if confirmed else "REVIEW", "missing_field": None}


for service, confirmed in [(None, False), ("export", False), ("export", True)]:
    print(json.dumps(triage(service, confirmed)))
