# Write prompts that survive a change of evidence

[Home](../README.md) · [简体中文](README.zh-CN.md) · **Hands-on · 20–35 min / Level 300**

## 0 · Best practices: challenge three predictions (3 min)

Use the App model picker with Fusion off. Start each example in a fresh session, except for follow-ups within it. Send the prompts, then run the references from the clone root. Record `input changed / expected / actual / mismatch`. Split A–C across three people when timed. These are techniques to try, not exclusive model features.

### 1 · Claude: teach a boundary with a contrasting pair

Instead of “find duplicate orders,” separate the rule, examples and new records. Change only one field between the examples.

```text
<rule>Duplicate only if both order ID and revision match.</rule>
<examples>A/r1 + A/r1 → DUPLICATE; A/r1 + A/r2 → UPDATE.</examples>
<case>B/r3 + B/r4</case>
<query>Return the label and the field that decides it. Cite only B.</query>
```

**2A · Select Claude and run [orders.py](examples/orders.py).** Send the case above, then replace only `B/r4` with `B/r3`. Compare both labels with the first two lines. For line 3 add a rule: different IDs mean DIFFERENT_ORDER. Test `B/r3 + C/r3`.

```bash
python 02-cache/examples/orders.py
```

<!-- demo: orders.py -->

**Check:** UPDATE → DUPLICATE → DIFFERENT_ORDER. **Pro tip:** if the first label does not flip, do not add more prose; check whether the rule and examples disagree.

### 2 · GPT: put exceptions before urgency

Try a short zero-shot contract before adding examples. Compare with “prioritize this urgent ticket.”

```text
Triage in order: missing service name → NEED_INFO; otherwise confirmed outage
→ P1; otherwise → REVIEW. Return only JSON with status and missing_field.
Ticket: “URGENT. Nobody can connect.” Service: not supplied.
```

**2B · Select GPT and run [triage.py](examples/triage.py).** Append `Service: export. Outage unconfirmed. Use null for no missing field.` Then change only the confirmation to true. Compare the three JSON objects in order.

```bash
python 02-cache/examples/triage.py
```

<!-- demo: triage.py -->

**Check:** NEED_INFO → REVIEW → P1. “Urgent” cannot supply the missing service. **Pro tip:** keep an ambiguous ticket out of your examples as a blind test. A valid JSON shape does not prove the decision is correct.

### 3 · Context and cache: reuse the policy, not the last answer

Choose either model. Send these as **two separate turns in one conversation**. Keep the model, reasoning effort and tools unchanged.

```text
For every new build, use only its own evidence. PASS requires tests and
approval. Otherwise HOLD and name what is missing. Build 81: tests passed,
approval recorded. Return build ID and verdict.
```

```text
Build 82: tests passed. No approval recorded.
```

**2C · Run [approvals.py](examples/approvals.py).** Compare each turn with its own build number. In a scratch copy add `"approval"` to build 82 only. Send the same correction to the App and rerun the copy. Both should now pass.

```bash
python 02-cache/examples/approvals.py
```

<!-- demo: approvals.py -->

**Check:** originally 81 PASS, 82 HOLD — missing approval. **Pro tip:** append the new facts rather than pasting the whole policy again. Start fresh for a new policy or access scope. A saved turn is not proof of a cache hit; the measured control below checks actual counters. Never infer savings from these short prompts.

## Apply it at KUKA · Two desks, one report

**Handoff:** pick one incorrect or borderline answer. Keep it as a regression case before comparing cache reads.

At 08:20 KUKA’s virtual commissioning team has a reporting incident. Apply the revision pair to R&D, the missing-field rule to IT and the two-turn pattern to both. Can reviewers reuse a long dossier across L1/L2 investigations without carrying yesterday’s verdict forward? Python remains the authority for production metrics.

**Two desks, one report.** R&D checks whether the simulated cycle was classified correctly. IT operations checks whether engineers can retrieve the report reliably. An API outage tells us nothing about the cycle time. Split into pairs by desk; use the same GitHub Copilot model within a pair, one person per prompt style. Compare desks at the end. Use recorded counters during class. Optional CLI measurements are separate from the App and consume Copilot quota; no vendor keys or direct endpoints.

## 1 · Design the control in the App (2 min)

Start an Interactive session. Switch Fusion **off** so that model changes cannot explain differences. Choose your assigned Copilot model. Ask:

```text
Read 02-cache/probe.py and 03-agent/ticket.json. No edits or tool execution
other than reading these files. Trace the B, D and A requests. Which fields
move, which tokens might Copilot add, and which comparison is confounded
by conversation history? Predict the labels before checking the expected list.
```

The shared dossier contains RD-417 and 96 resolved examples. The three independent audit questions reuse the letters as **probe IDs**, not the raw scalar rows from Lab 01. B: 10.000 s at r2 beats 9950 ms at r1 → REVIEW. D: two different r2 values → QUARANTINE. A: a late 10100 ms at r1 cannot displace 9999 ms at r2 → OK.

| Arm | Session boundary | What changes |
|---|---|---|
| early | Three fresh sessions | Trace ID before the dossier |
| stable | Three fresh sessions | Trace ID and current record at the end |
| resume | One session, three turns | Send dossier once; append only the new question |

The first two arms are interleaved by case. A random batch ID separates runs. The digest covers the local prefix only; for resume it identifies the original dossier, not the growing conversation. A matching digest is **not** a measured hit.

## 2 · Run four turns in Copilot App (5 min)

1. **Reset after the warm-up.** New local Interactive session, Fusion off. Select Claude Haiku 5.5 or GPT-5.6 Luna. Use medium reasoning effort for IT if offered, default for code. Record the actual selection. Keep project instructions, agent, tools and MCP unchanged. No attachments, file reads or tool calls in this run.
2. **Pick a desk below.** Select the same model as in the App. One partner selects Common, the other Model-specific. Copy turn 1 into the App; paste only its synthetic JSON reply back here. Check fields before revealing the answer. The page grades locally; it does not change the App's model or measure tokens.
3. **Append turns 2–4 in order** in that same conversation. Only the case changes. Start a new session for another desk, style, model or policy. If you compact history, change tools or pause for a long time, mark a new batch: the prefix may change or cached data may expire. Copilot exposes no vendor TTL, key or breakpoint control in this exercise.

<!-- workbench -->

**Reading on GitHub?** Open the [interactive lab](https://kinfey.github.io/hol_ghc_kuka/02-cache/#practice) or preview the eight messages offline with `python 02-cache/review.py claude --scenario ops`. Substitute `gpt` or `code` as needed.

**R&D · RD-417.** Filter by layout and cycle before selecting the highest revision. L2/20 is REVIEW at 10,000 ms; L2/40 is OK at 9,720 ms with both IDs. L2/7 is CONFLICT and L2/13 INVALID; neither gets a numeric result. Do not rescue a malformed winner with an old value.

**IT operations · OPS-417.** Replay the earlier eight minutes in `02-cache/ops.json`. Keep only complete `prod/report-api` samples. Sort by time, take the latest two and check continuity **before** thresholds. A missing metric or gap means UNKNOWN. A minute is bad at p95 ≥ 800 ms **or** errors ≥ 2%. These are fictional service thresholds, not robot limits. All actions are recommendations only.

| Turn | What the operator sees | Required handoff |
|---|---|---|
| 1 · spike | M01 healthy, M02 exactly 800 ms; ignore test traffic | WATCH / OBSERVE · M01, M02 |
| 2 · sustained | M03 850 ms, M04 exactly 2% errors; 08:05 still partial | SEV2 / PAGE_ONCALL · M03, M04 |
| 3 · gap | 08:05 belongs to `render-worker`, not the API. M04 and M06 are not consecutive. | UNKNOWN / CHECK_TELEMETRY · `[]`; do not close the incident |
| 4 · recovery | M07 and M08 healthy; incident still open | RECOVERED / VERIFY_RECOVERY · M07, M08; verify access manually |

![Workshop workbench: grading the missing minute](../assets/ops-en.png)

**Anthropic / Claude:** replace “check for trouble” with a sourced `<documents>` runbook, `<instructions>` for scope, then `<examples>` contrasting 799 ms at 0% versus 2% errors. Append `<case>` and `<query>` last. For code, contrast equal units with a 1 ms conflict. Examples teach boundaries; their IDs are never evidence.

**OpenAI / GPT:** start zero-shot. Replace “explain every step” with an ordered decision contract: filter → check continuity → classify → emit only `status`, `action`, `evidence`. In code, INVALID takes priority over CONFLICT. When a check fails, test one change in a fresh arm: “After filtering, require a timestamp difference of exactly 60 seconds; otherwise return UNKNOWN, CHECK_TELEMETRY and [].” Keep all four inputs. Do not assume the rewrite works.

## 3 · Check quality before cache counters (3 min)

```bash
python 02-cache/ops_check.py
python 02-cache/review.py --report 02-cache/code-2026-12-16.json
python 02-cache/review.py --report 02-cache/ops-2026-12-16.json
```

| Recorded Copilot run · common → tailored | Exact / 4 | T2–4 reads | T2–4 writes | All API ms |
|---|---|---:|---:|---:|
| R&D · Claude | 4 → 4 | 82,629 → 84,177 | 1,724 → 1,721 | 16,091 → 14,296 |
| R&D · GPT | 4 → 4 | 50,381 → 50,576 | 758 → 776 | 12,784 → 12,073 |
| IT · Claude | 4 → 3 | 81,925 → 83,114 | 1,416 → 1,253 | 11,085 → 13,987 |
| IT · GPT | 4 → 3 | 49,953 → 50,109 | 484 → 508 | 11,808 → 10,506 |

Both tailored IT prompts missed all three fields on the gap. Reject those recommendations despite higher reads. Run `ops_check.py` as an independent decision check, not as a live paging tool. One run per style cannot establish causality or a model ranking. The separate B/D/A control below tests session design, not prompt style.

### Optional live replay outside the clock

`python 02-cache/review.py gpt --scenario ops --effort medium --run` sends eight prompts (two sessions). Substitute `claude` for the other model. For R&D use `--scenario code` without `--effort`. The following separate cache control sends nine prompts per model.

In the App’s working copy run the commands for **one** lane. The first line previews prompts without sending anything. Use the second and third only with an approved account, default GitHub provider and no BYOK overrides.

```bash
python 02-cache/probe.py claude
python 02-cache/probe.py claude --run
python 02-cache/probe.py claude --sequence --run
```

```bash
python 02-cache/probe.py gpt
python 02-cache/probe.py gpt --run
python 02-cache/probe.py gpt --sequence --run
```

Each successful run prints a path under `.measurements/`. Supply the two paths for your model to `python 02-cache/compare.py` separated by a space. Do not mix repetitions. The table excludes B from follow-up totals. If the CLI, model or quota is unavailable, use the dated capture below, marked **recorded evidence**, not your own run.

```bash
python 02-cache/compare.py 02-cache/copilot-2026-12-16.json
```

![18 verified Copilot responses, summarized from the recorded run](../assets/cache.png)

### Interpret the recorded cache control

The instrument verifies `providerId=copilot`, the pinned model, no requested tools, one model call and the exact label. Copilot’s `--usage-output-file` supplies `modelMetrics[model].usage.cacheReadTokens` and `cacheWriteTokens`. A resumed session reports cumulative values on the verified CLI build. Subtract the previous snapshot; never add cumulative rows. Missing counters are not zeros. The API time field is not end-to-end wall time.

| Copilot capture · 2026-12-16 | Early D+A reads | Stable D+A reads | Resume D+A reads | Stable → resume writes |
|---|---:|---:|---:|---:|
| Claude Haiku 5.5 | 36,214 | 36,214 | 61,572 | 24,929 → 607 |
| GPT-5.6 Luna | 21,318 | 21,318 | 38,551 | 17,167 → 145 |

Moving the ID alone delivered **no observed extra reads** in fresh sessions. The first turn already had reads: Copilot adds instructions and tool context. Resuming showed more reads and fewer writes, but also changed history and prompt size. This is not proof of a guaranteed hit, a provider-specific breakpoint, or percentage savings. GPT’s early follow-ups took 4,291 API ms versus 4,427 resumed: extra reads did not beat every latency baseline.

## 4 · Decide how to run the review queue (2 min)

**Claude lane:** make revision precedence explicit, separate immutable rules from evidence with headings, and ask for a single verdict. Keep the same tool definitions. For **GPT**, name the output enum, put the priority rule before the examples, append only the new trace, and state that a previous answer is not evidence. Keep the measured prompts identical across models for the baseline; test wording changes in a separate run. Neither lane exposes direct control over vendor cache TTL or keys in this exercise.

In the App ask: `Compare D+A reads, writes and API milliseconds within each model. What would invalidate reuse? Recommend a session boundary for the next shift.` Accept only a recommendation that starts a new session on policy, permissions or project changes. For a rollout, alternate arm order over multiple independent shifts, track invalid answers and p95 latency, then compare actual charged credits per accepted verdict. Do not pool raw token counts across tokenizers.

**Abort conditions:** model mismatch, counters reset, multi-call answer or wrong label invalidates the batch. In an exploratory run GPT treated two equivalent r2 representations as a conflict. The measured baseline isolates that edge in the deterministic Lab 03 tests instead of treating a wrong answer as a saving.

[Copilot programmatic reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-programmatic-reference) · [Copilot pricing](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing) · [Next: release](../03-agent/README.md)
