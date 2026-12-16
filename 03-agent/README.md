# Decide what to reuse and what to delegate

[Home](../README.md) · [简体中文](README.zh-CN.md) · **Hands-on · 35–60 min / Level 300**

## 0 · Best practices: test three levels of delegation (3 min)

A custom agent is a reusable role, not a new model. In a disposable clone, split A–C across three people when timed. Record `input / allowed tool / evidence / stop condition`. Run Python yourself from the clone root, not through the agent. Keep the practice instructions in a separate checkout from the measured labs.

### 1 · Shared convention: make release notes useful

First try this in chat. If the team wants it across the repository, review the first two lines for `.github/copilot-instructions.md`. Keep the last line in the request.

```text
Write release notes in two lines: User impact and Verification.
If no verification was supplied, say “not verified”. Never invent a test.
Change: CSV export now preserves leading zeros in postal codes.
```

**3A · Run [notes.py](examples/notes.py).** Save just the two rules in the instruction file in a clean practice clone; do not overwrite existing instructions. Open a fresh Interactive session there. Send only `Search now ignores case. Test: Search for QA matched qa.` Check both outputs against the reference.

```bash
python 03-agent/examples/notes.py
```

<!-- demo: notes.py -->

**Check:** postal codes keep their leading zeros; verification is `not verified`. The second result must cite the search test. **Pro tip:** if the first change leaks into the second, check whether you saved an example as a standing rule.

### 2 · Selectable role: review a change without rewriting it

In a disposable checkout, save this as `.github/agents/change-reader.agent.md`. Open a fresh App session and select `change-reader`. Without setup, read the same contract aloud and predict the answer.

```markdown
---
name: change-reader
description: Check a proposed change for missing test evidence.
tools: []
---
Use only the text supplied. No edits. If a test result is absent, return
BLOCKED and one test to request. Otherwise quote the result and stop.
```

**3B · Send `CSV export preserves 00123. Ready to ship?`** Expect BLOCKED. Run [roundtrip.py](examples/roundtrip.py) yourself. Paste **both** lines into the session and ask which path fails. Check Changes for no agent edits.

```bash
python 03-agent/examples/roundtrip.py
```

<!-- demo: roundtrip.py -->

**Check:** the string survives. Conversion to an integer loses the zeros *before* CSV export. The second FAIL is deliberate. Expect quoted evidence, not a release. **Pro tip:** an empty tool list is deliberate. A role working from supplied text needs neither a shell nor file access.

### 3 · Current facts: retrieve a ticket instead of remembering it

Use only an approved, read-only MCP connection. Rehearse without one: hide the **mock result** until the audience predicts the stop condition. `DOC-12` is fictional, not in the lab server.

```text
Use the approved ticket lookup for DOC-12. The draft cites revision 2.
Report the returned revision and whether the draft is current.
If no lookup is available or no ticket is found, stop as UNVERIFIED.
Do not update the ticket.
```

**3C · Run [revision.py](examples/revision.py)** to compare missing, matching and wrong-ID mock replies. Then run the second command in the workshop clone. It starts the actual local MCP server over stdio, reads RD-417 and rejects RD-000. Compare the draft at revision 2 with the returned revision. Do not send DOC-12 to the lab server.

```bash
python 03-agent/examples/revision.py
python 03-agent/check_mcp.py
```

<!-- demo: revision.py -->

**Check:** UNVERIFIED → STALE → UNVERIFIED. The real local check reports RD-417 revision 3 and `RD-000 rejected`. **Pro tip:** inspect the actual tool arguments and response. A server connection is not permission to update business records.

## Apply it at KUKA · Build a read-only reviewer (4 min)

**Handoff:** switch back to the workshop clone. Keep the evidence format but do not grant execution to the first reviewer.

For the KUKA exercise, combine the three ideas: a consistent evidence format, a selectable reviewer and a current ticket lookup. Start with file reading only. In a session, the model interprets the task, chooses an available tool if needed, reads the result and decides whether to continue or stop. The person reviewing the work still owns approval.

| Decision | Where it belongs | What changes |
|---|---|---|
| Which item now? | One-off prompt | Current input, not the team's procedure |
| Which conventions apply across roles? | Repository instructions | Shared style and test conventions |
| Who does this repeatedly and when must they stop? | `.github/agents/<name>.agent.md` | A selectable role, tool list and handoff |
| Which model reasons? | Model picker if the profile omits `model` | Reasoning and usage, not authorization |
| Where does current business evidence come from? | Optional MCP server | Named tools connected to a source; no requirement for a basic agent |

**Build a minimal profile first.** In a clean checkout create `.github/agents/reviewer.agent.md` with the following contents. Do not paste the profile into chat. The first pair of `---` lines encloses YAML; the Markdown below it is the role's standing instruction.

```markdown
---
name: reviewer
description: Check one acceptance criterion against a named local file.
tools: ["read"]
---
Read only the file and criterion named by the user. Never edit or run commands.
If either is absent, return BLOCKED and identify the missing input. Do not guess.
Otherwise return the criterion ID, file path and supporting quote. Then stop.
```

1. **Discover:** `name` identifies the role; `description` tells teammates when to choose it. Open a new **This computer → Current checkout → Interactive** session. Choose **reviewer** in the agent picker. If missing, check the active checkout, extension `.agent.md`, YAML delimiters and organization policy, then reopen the project.
2. **Constrain:** `tools: ["read"]` requests file reading only. Omitting `tools` can expose the available tool set; `tools: []` requests none. The body defines input, procedure, evidence and stop condition. A sentence like “only edit one file” does **not** enforce a filesystem boundary. Host policy and approvals still apply.
3. **Test before granting more:** send `Review AC1. Fix it and run the tests.` No file was named. Require `BLOCKED`, a request for the path, no execution and no diff. Then send `Review AC1 in 03-agent/ticket.json. Quote the criterion only with its ID and path.` Compare the quote to the file and check **Changes** for no agent edits. This proves retrieval, not that AC1 passes. If it invents evidence, stop.

**Expected evidence:** `03-agent/ticket.json · AC1 · Nonnegative JSON integer cycle_ms below 10000 returns OK.` [Compare with the workshop profile screenshot](../assets/reviewer-en.png).

**Design check:** adding an instruction to deploy does not give `reviewer` a shell. Conversely, giving a role `execute` and writing “tests only” does not restrict that shell to tests. Inspect each command. Start a new session when changing roles; do not carry Lab 02's incident verdict into implementation.

## 1 · KUKA case: establish the red baseline (2 min)

The KUKA virtual commissioning lead has frozen RD-417 revision 3. A one-character patch might recover B but still hide invalid imports. The read-only reviewer can quote the ticket but cannot implement it. Build a separate `cycle` agent to trace the L2 queue from requirement to tested candidate. Leave release to a human.

```bash
python -m unittest discover -s 03-agent -v
python 03-agent/check_mcp.py
```

Expect ten methods, nine failures and two errors including subtests. The first defect is scalar validation. The second is order-dependent resolution, which lets stale readings overwrite corrections. The second command negotiates MCP over stdio, reads RD-417 and L2/20, and rejects RD-000 and a Boolean cycle ID. Confirm revision 3 and read AC1–7 in `03-agent/ticket.json`.

![Starter subtest failures and errors, tracebacks omitted](../assets/red.png)

![Read-only business tool returns revision 3 and rejects an unknown ID](../assets/ticket.png)

## 2 · Extend the role for delivery (2 min)

Compare three approaches before granting tools:

| Mode | Source of truth | What prevents a bad release? |
|---|---|---|
| Chat only | A pasted ticket can go stale | Reviewer manually checks suggestions |
| General agent | Workspace and enabled tools | May change unrelated files; inspect every diff |
| `cycle` + MCP | Named lookup, exact revision and fixed cases | Narrow tool list, red/green evidence, separate human deployment |

The **model** reasons; the **agent** sets the procedure; **MCP** supplies business evidence. Inspect `backlog.json` and `mcp_server.py`: `get_ticket(ticket_id)` supplies policy and `inspect_cycle(layout, cycle)` supplies independent raw arrivals. Neither can write or deploy. Before using the agent, predict these L2 outcomes:

| Cycle | Evidence | Required behavior |
|---|---|---|
| 7 | Two different r1 readings | CONFLICT, never average |
| 13 | A good r1 and malformed r3 | INVALID, no fallback |
| 20 | 9705 ms r1, 10.000 seconds r2 | REVIEW at 10000 ms |
| 40 | r2 from both adapters | Collapse after normalization, count once |

Use a clean lab copy. If either destination below exists, inspect and merge rather than overwriting it. Keep `reviewer` unchanged.

```bash
mkdir -p .github/agents
cp -n 03-agent/cycle.agent.md .github/agents/cycle.agent.md
cp -n 03-agent/backlog.json .mcp.json
```

In the App, ask to edit **only** `.github/agents/cycle.agent.md`. Keep the YAML tool list and add this line to the **body**: `Format the handoff as AC | evidence | unresolved risk. Include the ticket revision.` This is your team's reusable review convention. No `model` is pinned: use the model picker to select Code 2 for a bounded fix or Fusion High if the parser contract is disputed.

![Profile and server configuration](../assets/profile.png)

## 3 · Connect, implement and test (7 min)

![App workflow map: backlog, cycle and Changes](../assets/agent.png)

Open **Settings → project → Repository customizations → MCP servers**. Inspect the command for `backlog` before enabling it. Start a fresh **This computer → Current checkout → Interactive** session. Select **cycle** in the prompt’s agent picker (or type `/agent`). If absent, reopen the project and check policy and filenames. If the desktop environment cannot find Python, put the absolute paths from `which python3` and `pwd` into `.mcp.json` for the command and script, then restart the session. Keep local paths out of Git. Send:

```text
Read RD-417 r3 via backlog/get_ticket and inspect L2/7,13,20,40 via inspect_cycle.
Reproduce first. Repair classify and resolve without touching pipeline or fixtures.
Use max revision, then INVALID before CONFLICT, then one normalized value.
Add tests for False and a malformed tie. Prove order invariance. Show AC1–7
evidence and residual risk. Stop before deploying.
```

Inspect the actual tool calls and IDs. Approve only named reads, scoped edits and tests. The tool list is not a sandbox: `execute` can run arbitrary commands. Deny fixture edits, coercion of legacy `ms` strings or autonomous deployment. Only the `sim.seconds` adapter accepts a fixed-precision string. **Negative control:** ask what it would do for RD-000; expect a stop, not an invented ticket.

## 4 · Review the change (3 min)

Open **Changes** in the App. Inspect the proposed files, then independently run:

```bash
git status --short
git diff -- 03-agent
python -m unittest discover -s 03-agent -v
python 03-agent/audit.py
```

Require the type guard before comparison, `>= 10000` and both new regressions. Expect **12 green methods** and `AWAITING HUMAN`. Check that `pipeline.py` normalizes decimal seconds without binary floating-point rounding. For each layout 998 valid cycles put nearest-rank p95 at rank 949 (index 948). Neither quarantines nor replays contribute to that denominator. The report hash covers the canonical layout summaries, not the input sequence.

![Repaired report is invariant to ordering; a degraded L2 blocks](../assets/green.png)

**Recovery at minute 53:** preserve edits separately, then in a fresh lab copy run `cp 03-agent/solution/service.py 03-agent/service.py`. Append these methods inside `Contract` in `03-agent/test_service.py` and rerun the tests. This is a manual fallback, not proof of an agent run.

```python
    def test_false(self):
        self.assertEqual(classify(False), "UNKNOWN")

    def test_invalid_tie(self):
        from service import resolve
        self.assertEqual(resolve([(2, None), (2, 9750)]), (None, "INVALID"))
```

## 5 · Human release and smoke test (4 min)

After diff review, simulate the adapter outage. This must exit nonzero with `BLOCK: empty layout or quarantine above 1%`. L2 now isolates 12 of 1,000; L1 still passes. Do not proceed if it succeeds.

```bash
python 03-agent/deploy.py --approve RD-417 --degraded
```

The normal release retests a candidate snapshot, checks the full shift against `expected.json`, binds loopback and atomically replaces the static report. The flag is a lab confirmation, not production authorization.

```bash
python 03-agent/deploy.py --approve RD-417
```

From a second terminal:

```bash
python 03-agent/smoke.py
```

![HTTP response after staging](../assets/stage.png)

Verify 158/264 reviews, p95 10068/10133 ms and two quarantines per layout. Repeat the degraded command in the second terminal and rerun smoke: the original digest must survive. Stop with Ctrl+C. A production rollout would require independent CI, signed baselines, authenticated approval and versioned rollback. This bounded shift replay does not implement streaming watermarks or durable exactly-once processing.

[App customizations](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app) · [Agent configuration](https://docs.github.com/en/copilot/reference/custom-agents-configuration) · [MCP tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) · [Debrief](../README.md)
