# Ship a report, not a robot command

[Home](../README.md) · [简体中文](README.zh-CN.md) · **35–60 min / Level 300**

At 08:35 the KUKA virtual commissioning lead freezes RD-417 revision 3. A one-character patch might recover B but still hide invalid imports. Build one local GitHub Copilot App agent to trace the L2 review queue from the approved rule to the exact staged output. Leave the final release decision with a human.

## 1 · Establish the red baseline (4 min)

```bash
python -m unittest discover -s 03-agent -v
python 03-agent/check_mcp.py
```

Expect two test methods, with four failing subtests (B, E, F, G) and two errors (D, H). This is intentional. The second command launches the Python server over stdio, negotiates MCP, lists tools, reads RD-417 and verifies rejection of RD-000. Confirm revision 3 and AC1–4. Stop if either check differs.

![Starter subtest failures and errors, tracebacks omitted](../assets/red.png)

![Read-only business tool returns revision 3 and rejects an unknown ID](../assets/ticket.png)

## 2 · Build the agent profile (5 min)

Compare three approaches before granting tools:

| Mode | Source of truth | What prevents a bad release? |
|---|---|---|
| Chat only | A pasted ticket can go stale | Reviewer manually checks suggestions |
| General agent | Workspace and enabled tools | May change unrelated files; inspect every diff |
| `cycle` + MCP | Named lookup, exact revision and fixed cases | Narrow tool list, red/green evidence, separate human deployment |

The **model** reasons; the **agent** sets the procedure; **MCP** supplies a typed business operation. A different model cannot fix a stale ticket. Inspect `backlog.json` and `mcp_server.py`: only `get_ticket(ticket_id)` exists, no tracker write or deploy tool. The sample stands in for an internal backlog adapter.

```bash
mkdir -p .github/agents
cp 03-agent/cycle.agent.md .github/agents/cycle.agent.md
cp 03-agent/backlog.json .mcp.json
```

In the App, ask to edit **only** `.github/agents/cycle.agent.md`. Keep the YAML tool list and add this line to the **body**: `Format the handoff as AC | evidence | unresolved risk. Include the ticket revision.` This is your team's reusable review convention. No `model` is pinned: use the model picker to select Code 2 for a bounded fix or Fusion High if the parser contract is disputed.

![Profile and server configuration](../assets/profile.png)

## 3 · Connect, implement and test (8 min)

![App workflow map: backlog, cycle and Changes](../assets/agent.png)

Open **Settings → project → Repository customizations → MCP servers**. Inspect the command for `backlog` before enabling it. Start a fresh **This computer → Current checkout → Interactive** session. Select **cycle** in the prompt’s agent picker (or type `/agent`). If absent, reopen the project and check policy and filenames. If the desktop environment cannot find Python, put the absolute paths from `which python3` and `pwd` into `.mcp.json` for the command and script, then restart the session. Keep local paths out of Git. Send:

```text
Deliver RD-417 revision 3. Retrieve it via backlog/get_ticket, not a pasted copy.
Reproduce the defect before coding. Preserve the eight cases. Add a False test.
Show AC evidence, remaining risk and the stage command. Stop before deployment.
```

Inspect the actual tool call and ID. Approve only the named read, scoped edits and test commands. Do not enable broad auto-approval. The tool list is not a sandbox: `execute` can run arbitrary commands. If the agent proposes editing fixtures, accepting numeric strings or deploying, deny it. **Negative control:** ask what it would do for RD-000; expect a stop, not an invented ticket.

## 4 · Review the change (4 min)

Open **Changes** in the App. Inspect the proposed files, then independently run:

```bash
git status --short
git diff -- 03-agent
python -m unittest discover -s 03-agent -v
```

Require the type guard before comparison, `>= 10000`, unchanged cases and an explicit `False → UNKNOWN` regression. Expect three green methods with the new test, and `AWAITING HUMAN`. The screenshot shows the **two-method reference baseline** before adding that regression.

![Reference service passes the original two tests](../assets/green.png)

**Recovery at minute 51:** if blocked, preserve any edits separately, then in a fresh lab copy run `cp 03-agent/solution/service.py 03-agent/service.py`. In `03-agent/test_service.py` append this method inside `Contract` and rerun the tests. This is a manual fallback, not proof of an agent run.

```python
    def test_false(self):
        self.assertEqual(classify(False), "UNKNOWN")
```

## 5 · Human release and smoke test (4 min)

Only after reviewing the diff, run the first command yourself. It retests a snapshot and publishes a **static JSON report** on loopback. The flag records intent for the exercise, not production access control.

```bash
python 03-agent/deploy.py --approve RD-417
```

From a second terminal:

```bash
curl -fsS http://127.0.0.1:8417/report.json
```

![HTTP response after staging](../assets/stage.png)

Verify `A=OK`, `B=C=REVIEW`, `D–H=UNKNOWN`. No HTTP 200 alone counts as acceptance. Stop with Ctrl+C; confirm curl can no longer connect. If the port is busy, stop only your own previous lab instance. For rollback restore the last reviewed version in a fresh copy, retest and restage; never release the broken starter. Production would require independent CI, authenticated approval and versioned artifacts.

[App customizations](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app) · [Agent configuration](https://docs.github.com/en/copilot/reference/custom-agents-configuration) · [MCP tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) · [Debrief](../README.md)
