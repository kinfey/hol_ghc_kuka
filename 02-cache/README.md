# Prompts, context and cache: three different decisions

[Home](../README.md) · [简体中文](README.zh-CN.md) · **Level 300**

**“Make this more accurate” is not a cache setting.** A prompt defines the decision. Context supplies the available facts, including previous answers, files and tool output. A prompt cache may reuse computation for matching input, not a verified business answer. A long conversation can have excellent reuse and still apply yesterday's approval to today's build.

## At what point does caching lose money?

**Start with a counterexample.** A shift uses a 10,000-token runbook ten times. At the default rates below, writing the prefix costs 1.25 times ordinary input; reading costs 0.1 times. With only **two** full reads and eight writes, the prefix costs 10.2 ordinary passes. With **three** reads and seven writes, it costs 9.05. For these two models the break-even read share is just over 21.7% of all requests, assuming the same prefix length. This is not a universal hit-rate target.

**[Live cost calculator](https://kinfey.github.io/hol_ghc_kuka/02-cache/#prefix-cost)** · USD per 1,000 identical batches, ordinary processing → cache scenario. Count the first write; every miss rewrites the whole prefix. Only the prefix is cached. The changing suffix and output are charged every time. No partial hits, long context or plan discounts. This models prices, not App settings.

<div id="prefix-cost"></div>

<!-- calculator -->

**Try 9 → 2 reads**, holding 300 output tokens fixed. GPT goes from $24.00 without caching to $8.30 at nine reads, but $24.40 at two. Then change output to 100: both totals fall by $2.40. Cutting output and preserving a prefix are independent levers. Do not shorten the response by deleting evidence.

### Debug a cost regression without changing five things

1. **Isolate the changed prefix.** Fix model, effort, tool list, schema order and policy version before the batch. For Claude, keep the manual and contrasting examples stable. For GPT, freeze the ordered exceptions and JSON field order. Move request IDs and timestamps to the case. Compare call-level reads **and writes** before and after one change. Never reuse stale policy to keep a hit.
2. **Reduce before attaching.** Instead of 2,154 events, give the reviewer L2/20 and both revision IDs, the normalized values, and a pointer to the full report. For a disagreement, retrieve the raw rows. A local calculation should produce p95; ask the model to explain a discrepancy, not recompute it.
3. **Separate output from investigation.** First request `status, action, evidence` only. Run the schema and action checks. On failure, send one corrective request: `For the gap case only, list report-api timestamps, their interval, and which rule rejects the worker. Do not reclassify other cases.` Count that retry. Stop if evidence is still missing.
4. **Retire the thread deliberately.** CLI `/context` before a large tool result; `/compact focus on RD-417 r3, failing IDs and unresolved decisions` for related work. Reattach source evidence and start a new measurement series. Use `/new` when the policy or access boundary changes. In the App start a fresh Interactive session with just the approved handoff.

[GitHub context and cache guidance](https://docs.github.com/en/copilot/tutorials/optimize-ai-usage) · [Anthropic cache invalidation](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [OpenAI prefix matching](https://developers.openai.com/api/docs/guides/prompt-caching). Vendor API breakpoints, retention and routing keys are not controls in a Copilot chat prompt.

## Two cost decisions that point in opposite directions

![Estimated USD per thousand follow-up batches and per thousand correct IT decisions](../assets/budget-en.svg)

**Left: reuse a manual.** Each batch is the same two follow-ups D and A after case B, excluding B. In the fresh arm each prompt carries the stable manual; in the resumed arm append only the trace. Both arms scored 2/2 per model. At [GitHub default rates](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing) on 17 Dec 2026, estimated cost fell **80.4% for Claude Haiku 5.5 and 81.6% for GPT-5.6 Luna**. This extrapolates one recorded batch, not 1,000 measured runs. History and output also changed.

| Per D+A batch | Ordinary input | Cache read | Cache write | Output | USD / 1,000 batches |
|---|---:|---:|---:|---:|---:|
| Claude fresh → resume | 8 → 8 | 36,214 → 61,572 | 24,929 → 607 | 642 → 102 | 3.800 → 0.743 |
| GPT fresh → resume | 6 → 6 | 21,318 → 38,551 | 17,167 → 145 | 98 → 68 | 4.837 → 0.890 |

**No “cached output” discount.** In these CLI captures ordinary input is total input minus reads and writes. Price the four columns separately per million: Claude `0.10 / 0.01 / 0.125 / 0.50`, GPT `0.20 / 0.02 / 0.25 / 1.20`. Generated output is charged now. If a prior reply later forms part of a matching prefix it may become cached **input**, not free output. Never double-count writes or assume an invoice discount.

**Where did the GPT saving come from?** Per 1,000 D+A batches, 17,022 fewer writes saved $4.2555. The 17,233 extra reads cost $0.34466. Shortening output by 30 tokens saved just $0.036. Ordinary input did not change. Net: **$3.94684**. Here, stop rewriting the manual before optimizing the last sentence.

**Right: compress a decision, not the proof.** All four IT turns count here. Claude's tailored prompt cut output from 1,058 to 832 tokens, GPT's from 331 to 250. Both dropped from 4/4 to 3/4. Divide total estimated cost by **accepted** decisions: Claude rose 29.6%, GPT 30.1%, even before remediation. The missed gap needs a timestamp, not a longer essay.

```text
Keep OPS-417 v1 fixed. New snapshot only. Return status, action and evidence IDs.
If API minutes are not adjacent, identify the missing minute in a separate
diagnostic only on request. Do not repeat the manual or prior verdicts.
```

Use this as a candidate for a new comparison, not the measured template. Keep identical tests for the gap and recovery. Reject any saving that changes the required action. [Reprice offline](budget.py): `python3 02-cache/budget.py` · [Session data](copilot-2026-12-16.json) · [IT data](ops-2026-12-16.json).

## Diagnose the failure before changing the prompt

| Symptom | Likely problem to test | Smallest useful intervention |
|---|---|---|
| JSON parses but the old code is described as fixed | Desired and observed behavior were conflated | Run the old code. Require separate `observed`, `required` and evidence fields. |
| Build 82 inherits build 81 approval | Prior context is being treated as current evidence | Pass a complete current snapshot, require matching IDs and a missing-data state. |
| A repeated manual is still expensive | Prefix, tool definitions, routing or session history changed | Fix model, effort and tools. Compare counter deltas within one model before claiming savings. |

**Use two layers.** Keep the stable scope, policy revision, unit conversions, exceptions, examples and output contract together. Append a small, complete case with its identifiers, timestamps and source. Do not put a changing trace ID above a long manual. Do not bury a policy change at the end of old history either: start fresh, restate the approved version and discard stale verdicts.

## Same evidence, two prompt designs

The business rule here is fictional: two consecutive bad **report-api** minutes justify a page. Errors ≥ 2% or p95 ≥ 800 ms mark a bad minute. Rows below are completed production samples; columns are ID, time, service, p95 ms and error percent. Give either prefix **the same payload**. Do not put expected answers in the live case.

**Anthropic / Claude.** Separate source material, instructions and examples. Pair examples that differ only in service identity. For long material, put the documents before the question. Ask for evidence you can check, not private reasoning.

```text
<documents><source>OPS-417 v1</source><rule>
Use the latest two completed production report-api minutes only.
Missing metrics or a gap => UNKNOWN. Bad: p95_ms >= 800 OR errors_pct >= 2.
Two bad => PAGE; one => WATCH; zero => OK. This is advice only.
</rule></documents>
<examples>Two adjacent bad API samples => PAGE.
Replace the second with a worker sample and leave only one API sample => UNKNOWN.</examples>
<instructions>Only use current rows. Return JSON with status and evidence
(chronological IDs, [] for UNKNOWN). No tools.</instructions>
```

**OpenAI / GPT.** Start with an ordered zero-shot contract. Put disqualifying conditions before the action. Add a single contrastive example only if repeated errors justify it.

```text
OPS-417 v1. No tools. Classify only the current production snapshot.
1. Filter completed report-api rows. Sort and take the latest two.
2. If fewer than two, any metric missing, or the interval is not exactly
   60 seconds, return {"status":"UNKNOWN","evidence":[]}.
3. Bad = p95_ms >= 800 OR errors_pct >= 2. Count 2/1/0 => PAGE/WATCH/OK.
Only JSON: status and evidence (two chronological IDs when known).
```

**Append this to either prefix:**

```text
Completed prod rows [id,time,service,p95_ms,errors_pct]:
[["M04","08:04","report-api",720,2],["W05","08:05","render-worker",945,4],
 ["M06","08:06","report-api",930,3]]
Classify this snapshot only.
```

**Change one fact:** expect UNKNOWN with no IDs. Change `render-worker` to `report-api` and expect PAGE with `W05,M06`. The label `W05` is opaque; the service field decides. Replace 945 with `null` and expect UNKNOWN again. This is a compact teaching contract, **not** the three-field production-style workbench below. In that workbench PAGE becomes `SEV2 / PAGE_ONCALL`, and recovery depends on incident state. The recorded scores belong to those full templates, not this rewrite.

## Context hygiene in Copilot App

For comparison use Interactive → Fusion off → choose the same model and supported effort, tools, agent and project instructions. Start a fresh session per strategy. For ongoing work keep the same session only while the decision, access scope and policy are stable. Put a compact evidence handoff in a new session after a scope change. Summarization or `/compact` where available may replace details and alter the reusable prefix. Reattach the original evidence before approving a decision.

```text
Policy: OPS-417 v1. Scope: prod/report-api. Confirmed IDs: M04, M06.
Missing: 08:05 API sample. Worker W05 is out of scope.
Unresolved: continuity. No page sent. Recheck against the current snapshot.
```

**Read the counters like an engineer.** If cumulative reads go 12,000 → 19,000 → 27,000, follow-ups read 7,000 and 8,000, not 46,000. This arithmetic is illustrative. Copilot may add stable system context, so even a fresh session can report reads. Missing fields are unknown; a reset invalidates subtraction. A provider's direct API cache keys, breakpoints and retention options are not App controls. Record model, calls, answer validity, cache reads/writes, API time and actual credits separately.

**What to do with the result:** the recorded fresh-session comparison below saw no extra reads from moving the ID alone. The two tailored IT prompts both missed the gap. Preserve the failed case, check time continuity in Python, then ask a model to explain the decision. The model can draft a handoff; it should not be your incident detector.

[Anthropic prompt guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) · [OpenAI reasoning guidance](https://platform.openai.com/docs/guides/reasoning-best-practices) · [Copilot CLI accounting](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-programmatic-reference)

## Applied examples · challenge three predictions

Use the App model picker with Fusion off. Start each example in a fresh session, except for follow-ups within it. Send the prompts, then run the references from the clone root. Record `input changed / expected / actual / mismatch`. These are techniques to try, not exclusive model features.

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

## Design the control in the App

Start an Interactive session. Switch Fusion **off** so that model changes cannot explain differences. Choose your assigned Copilot model. Ask:

```text
Read 02-cache/probe.py and 03-agent/ticket.json. No edits or tool execution
other than reading these files. Trace the B, D and A requests. Which fields
move, which tokens might Copilot add, and which comparison is confounded
by conversation history? Predict the labels before checking the expected list.
```

The shared dossier contains RD-417 and 96 resolved examples. The three independent audit questions reuse the letters as **probe IDs**, not the raw scalar rows from Topic 01. B: 10.000 s at r2 beats 9950 ms at r1 → REVIEW. D: two different r2 values → QUARANTINE. A: a late 10100 ms at r1 cannot displace 9999 ms at r2 → OK.

| Arm | Session boundary | What changes |
|---|---|---|
| early | Three fresh sessions | Trace ID before the dossier |
| stable | Three fresh sessions | Trace ID and current record at the end |
| resume | One session, three turns | Send dossier once; append only the new question |

The first two arms are interleaved by case. A random batch ID separates runs. The digest covers the local prefix only; for resume it identifies the original dossier, not the growing conversation. A matching digest is **not** a measured hit.

## Run four turns in Copilot App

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

## Check quality before cache counters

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

### Optional live replay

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

## Decide how to run the review queue

**Claude lane:** make revision precedence explicit, separate immutable rules from evidence with headings, and ask for a single verdict. Keep the same tool definitions. For **GPT**, name the output enum, put the priority rule before the examples, append only the new trace, and state that a previous answer is not evidence. Keep the measured prompts identical across models for the baseline; test wording changes in a separate run. Neither lane exposes direct control over vendor cache TTL or keys in this exercise.

In the App ask: `Compare D+A reads, writes and API milliseconds within each model. What would invalidate reuse? Recommend a session boundary for the next shift.` Accept only a recommendation that starts a new session on policy, permissions or project changes. For a rollout, alternate arm order over multiple independent shifts, track invalid answers and p95 latency, then compare actual charged credits per accepted verdict. Do not pool raw token counts across tokenizers.

**Abort conditions:** model mismatch, counters reset, multi-call answer or wrong label invalidates the batch. In an exploratory run GPT treated two equivalent r2 representations as a conflict. The measured baseline isolates that edge in the deterministic Topic 03 tests instead of treating a wrong answer as a saving.

[Copilot programmatic reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-programmatic-reference) · [Copilot pricing](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing) · [Next: release](../03-agent/README.md)
