required = {"tests", "approval"}
builds = {81: {"tests", "approval"}, 82: {"tests"}}

for build, evidence in builds.items():
    missing = required - evidence
    print(build, "HOLD: " + ", ".join(sorted(missing)) if missing else "PASS")
