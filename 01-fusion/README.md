# MAI Code 2, Flash or Copilot Fusion?

[English home](../README.md) · [简体中文](README.zh-CN.md) · **Level 300**

**A fast answer and a short review are different outcomes.** Ask what is uncertain. When you can cheaply verify each result, start small. When the work spans several dependent changes, budget for implementation. When the investigation itself changes shape, consider routing.

## Price a complete delivery, not a token

The shift owner needs **three artifacts**: eight old/new behavior pairs, eight replay decisions and six release handoffs. One wrong label rejects the entire artifact. We ran the same three requests through each mode on 17 Dec 2026. Each cell below is **metered AI credits**, not a list-price estimate.

![AI credits consumed and cost per fully accepted artifact](../assets/credits-en.svg)

| CLI mode | Source | Replay | Handoff | Accepted | Credits / accepted |
|---|---:|---:|---:|---:|---:|
| Flash | 0.04768 ✗ | 0.05067 | 0.08981 | 2/3 | 0.09408 |
| Code 2 | 0.58379 | 0.58679 | 0.57549 | 3/3 | 0.58202 |
| Fusion | 0.56890 | 0.55674 | 0.15231 | 3/3 | 0.42599 |

**The cheap path is incomplete.** Flash mispredicted the float. Counting all its calls and dividing by two does not deliver the third artifact. A **what-if** combining Flash's three calls with the separately observed Code 2 source call costs 0.771951 credits for the set. Routing source directly to Code 2 and the other two to Flash would cost 0.724272. These are retrospective combinations, not measured retries. At $60/hour, a single extra second of review costs $0.0167, more than the entire Fusion batch's $0.0128 credit equivalent. Automate the checker before optimizing routing.

**Why Fusion varied:** the first two requests routed to GPT-6.1 Terra, the last to GPT-6 Luna. One reported call per session, different cache states, no tools. This is a separate run from the latency chart. No evidence here prices a multi-call critique or proves a route will recur. Use the session total, never add model and agent subtotals to it. The [Fusion promotion](https://docs.github.com/en/copilot/tutorials/optimize-ai-usage) for paid plans runs through 31 Dec 2026; do not deduct another 30% from the meter.

```bash
python3 01-fusion/delivery_cost.py
# Optional: nine new paid sessions, not required to read the results
python3 01-fusion/delivery_cost.py --run my-delivery.jsonl
```

[Recorded replies and meters](delivery.jsonl) · [Prompts and acceptance tests](delivery_cost.py) · [Usage fields](https://docs.github.com/en/copilot/how-tos/copilot-sdk/features/usage-and-billing) · [Pricing](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing). The collector requires complete metering and divides `totalNanoAiu` by one billion. One credit represents USD 0.01, not necessarily incremental spend under a pooled allowance. Use the billing dashboard to reconcile charges.

### Escalate on evidence, not frustration

| Signal | Next move | Stop condition |
|---|---|---|
| A deterministic test rejects one row | Give Code 2 the failing input, current function and criterion, not the whole thread. | One repair; if it changes a fixture, reject it. |
| All rows pass but the digest changes | In App, open a separate Fusion High investigation. Ask for the smallest event permutation that breaks the reducer. | A reproducible witness; no patch yet. |
| Two defensible policies disagree | Use Max only to compare correction latency, auditability and rollback. | No decision from the owner? Stop. Another model cannot authorize policy. |

## Would you trust the fastest answer with the shift report?

![Median elapsed time and percentage of correct pairs in nine CLI sessions](../assets/speed-en.svg)

**The migration question:** for each input, predict what the unmodified Python function returns **and** what RD-417 requires. The float `10000.0` compares equal to the threshold, so the old `>` returns OK. It is not an integer, so the contract requires UNKNOWN. Flash missed this pair twice. A test of policy knowledge alone hides the mistake.

| Mode | Correct pairs in each run / 8 | Pooled | Median API | Process time range |
|---|---|---|---|---|
| MAI Code 2 Flash | 7, 8, 6 | 21/24 | 5.639 s | 10.815–14.854 s |
| MAI Code 2 | 8, 8, 8 | 24/24 | 5.050 s | 11.452–12.262 s |
| Fusion | 8, 8, 8 | 24/24 | 4.309 s | 10.715–11.426 s |

**Read the spread before the ranking.** Flash and Code 2 differed by only 15 ms in median elapsed time, yet only one Flash run passed every row. For this migration, run the old function to generate the observed column. Use Flash for candidate tests with a checker; compare Code 2 and Fusion on a new set of tickets before choosing a default.

17 Dec 2026 · Copilot CLI 1.0.128 · same source prompt, three rotated rounds, fresh sessions, no tools. Wall time includes CLI startup through exit; API time is not time to first token. `--model fusion` resolved via Auto to GPT-6.1 Terra for all three runs, one reported call each. No specific App tier or multi-model review is inferred. These are **eight repeated cases**, not 24 independent tasks. The separate four-run comparison below changes the prompt.

[Raw responses](benchmark.jsonl) · [Scorer and collector](benchmark.py). `python3 01-fusion/benchmark.py` scores offline. Adding `--run new.jsonl` sends nine billable requests. In the App use fresh Interactive sessions, alternate order, time to final answer, and record the actual tier separately.

## Three decisions before touching a model picker

| Work arriving today | First choice and advantage | What would change the decision? |
|---|---|---|
| Generate tests for an agreed CSV schema | **MAI Code 2 Flash** for short, repeated transformations and rapid feedback. Make the checker reject wrong types. | If the schema itself is disputed, more generated rows amplify the mistake. Get an owner to settle the rule. |
| Fix a parser, its callers and a report | **MAI Code 2** for longer tool-driven work, multi-file edits, root-cause analysis and refactoring. Give it a reproducible failure and an invariant. | If the fix is obvious and local, a fast targeted edit or ordinary code may be cheaper. |
| An intermittent CI failure becomes a question about data ordering | **Copilot Fusion** when the useful reasoning depth varies by request. Stay in the same investigation without guessing every underlying model. | Pin a model for a controlled comparison. Use deterministic code for the authoritative calculation. |

These are starting points, not an automatic Flash → Code 2 → Fusion chain. Both MAI models support coding workflows; **Flash** favors inexpensive iteration, **Code 2** favors sustained implementation. A one-line change can be a hard diagnosis. The number of files is not the decision rule.

## Two surfaces, two ways to delegate

**Copilot App, local agent.** Open the project → This computer → Current checkout → Interactive. Below the prompt choose the model. Turn Fusion **off** to select an available MAI model, or **on** for Standard, High or Max. Check the setting again in a new session: the picker can remember your last choice. Review proposed commands and Changes. The response information icon identifies the main agent, not every subagent. A preview can still be revised.

**GitHub.com, Copilot cloud agent (Coding Agent).** Use an approved repository or fork. From an issue, select Copilot as assignee and review the assignment options; alternatively use the Agents panel, choose the working repository and base branch, then select a model before sending. Attaching a repository as context is not selecting it as the working repository. The [cloud model list](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/changing-the-ai-model) includes MAI Code 2 and Flash. Availability depends on policy and entry point. With no picker the documented fallback is **Auto**; do not promise the App's Fusion tiers. Local uncommitted changes and local MCP connections are not part of that checkout.

**Flash assignment · test-only change.** Start from the deliberately broken starter. This is a diagnostic task; a red test is expected. Do not merge it as a completed fix.

```text
Only edit 03-agent/test_service.py. Add one regression proving that False
must yield UNKNOWN, not OK. Do not edit the implementation or fixtures.
Run python -m unittest discover -s 03-agent -p test_service.py -v before
and after. Separate the new failure from existing failures. Stop there.
```

**Code 2 assignment · implementation.** On the branch containing that test, give the next agent the specific failure, not the entire chat. If the branch is unavailable, include the regression in scope explicitly.

```text
Read 03-agent/ticket.json r3. Implement AC1–3 only in 03-agent/service.py.
Preserve resolve and pipeline.py. Check exact integer type before comparison.
Run the focused suite, then the full 03-agent suite. Report what remains red
under AC5–7, with file and test names. Do not change baselines or deploy.
```

Review the session logs, actual test commands and PR diff if one was created. A focused pass with a red replay suite is **partial progress**, not release approval. If CI cannot reproduce the environment, fix that mismatch before changing the model. If the agent rewrites expected values, reject that diff rather than buying another reasoning pass.

## Fusion: pay for a better question, not a longer answer

**Standard** selects one model per request. **High** is a candidate for a well-scoped investigation across components. **Max** is worth considering when a consequential design choice is unresolved despite a smaller reproduction. It does not recover missing business policy. Neither High nor Max guarantees a particular pattern.

| Runtime pattern | What it can add | What it cannot prove |
|---|---|---|
| Single | One response without extra review calls | That the answer was independently checked |
| Cascade | A judge accepts a draft or escalates it | That every task uses a stronger second model |
| Critique | Parallel independent critiques, aggregated for revision | That reviewers with the same missing input know the truth |

Fusion considers task complexity, service availability and cache boundaries. It selects patterns per request; you cannot pin Flash as drafter or Code 2 as judge. Extra calls can cost time and credits. Each step has its own model context limit. **High-value follow-up:** ask for a falsifiable alternative, then test it outside the model.

```text
No edits. r1=9705 ms and r2=10.000 s arrive in both orders. Compare last
arrival vs maximum revision. Show a two-row witness where they disagree.
Then give a case where max revision alone is insufficient. State what
evidence would make you reject your preferred design.
```

**KUKA decision:** reverse delivery makes last-arrival report 9,705 instead of 10,000. Maximum revision fixes that, not conflicting equal revisions. For a malformed r3, restoring a valid r1 silently changes policy. Ask High for these counterexamples. Reserve Max for a real trade-off, such as replaying late corrections versus publishing immutable snapshots. Require a decision table covering correction latency, audit history and rollback. A product owner must still choose the policy.

## What the two MAI models actually returned

Recorded 17 Dec 2026 (+08:00), **Copilot CLI**, not Fusion, desktop or cloud-agent telemetry. Same eight inputs, default effort, fresh sessions, one verified tool-free Copilot call per cell. The first prompt summarized the comparison; the second supplied executable Python and explicitly separated prediction from policy. Both wording and representation changed.

| Model / input | Required labels | Actual + required pairs | Missed rows | API ms |
|---|---:|---:|---|---:|
| Flash / summary | 8/8 | 4/8 | B E F G | 6,786 |
| Flash / source | 8/8 | 6/8 | B G | 3,882 |
| Code 2 / summary | 8/8 | 8/8 | — | 6,803 |
| Code 2 / source | 8/8 | 8/8 | — | 5,632 |

**The trap:** Flash reported REVIEW for the old code at exactly 10,000, the desired result rather than the observed OK. Even the source prompt missed equality. For a migration, generate the actual column by running the old function; have the agent explain differences. One run per cell with different cache reads does not establish a speed or quality ranking. No Fusion result is inferred.

[Captured prompts and pairs](mai-capture.json) · [Eight fixtures](cases.json) · [Offline scorer](score_mai.py). From the repository root:

```bash
python 01-fusion/score_mai.py
```

**Rollout rule:** sample similar tickets at the same commit. Alternate which model goes first. Record first-pass acceptance, rejected changes, total credits including failures, reviewer minutes and elapsed time to acceptance. Divide total credits by accepted changes, not attempts. If none pass, report the failure, not a cost of zero. The cost example below isolates model rates, not those end-to-end costs.

[GitHub MAI guidance](https://blog.github.com/changelog/2026-11-17-mai-code-2-and-mai-code-2-flash-in-github-copilot/) · [Microsoft model card](https://microsoft.ai/pdf/MAI-Code-2-And-MAI-Code-2-Flash-Model-Card.pdf) · [Cloud sessions](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-on-github) · [Fusion execution patterns](https://docs.github.com/en/copilot/concepts/models/copilot-fusion)

## Applied examples · three model decisions

From the clone root, open a fresh Copilot App Interactive session per example. Send the prompt before running the Python reference in a terminal. Record `model / prediction / actual / correction`. The runs below check behavior, not model speed or cost.

### 1 · MAI Code 2 Flash: extract facts without inventing them

Turn Fusion off in the model picker and choose Flash. Instead of “summarize the meeting,” ask for something you can check in seconds.

```text
Notes: QA owns the smoke test, due Friday. Update the release notes by
Monday; no owner assigned. Export only CSV: task,owner,due.
Use UNASSIGNED for a missing owner. Do not infer ownership from nearby text.
```

**1A · Run [owners.py](examples/owners.py).** Compare the CSV with the App reply. In a scratch copy replace `None` with `"Docs"` and rerun. Only the second owner should change.

```bash
python 01-fusion/examples/owners.py
```

<!-- demo: owners.py -->

**Check:** two rows, `smoke test,QA,Friday` and `release notes,UNASSIGNED,Monday`. **Pro tip:** count rows and check a deliberately missing field before processing a batch. A plausible guess can quietly assign work to the wrong team.

### 2 · MAI Code 2: make one bounded repair

With Fusion off, select Code 2. Replace “clean up the parser” with a narrow change and a test that must remain green.

```text
Python: def parse_count(raw): return int(raw) or None
Input is a nonempty string of decimal digits. "0" is a valid count.
Suggest a one-line fix and assertions for "0" and "12". Do not edit files
or broaden the input contract. Explain why the existing line loses zero.
```

**1B · Run [count.py](examples/count.py).** In a scratch copy replace the body of `parse_count` with the App suggestion. Rerun. Restore `or None` to see the assertion fail on `"0"`, then remove it.

```bash
python 01-fusion/examples/count.py
```

<!-- demo: count.py -->

**Check:** `return int(raw)` preserves 0 and 12. Reject a fix that returns the string `"0"` or silently accepts missing input. **Pro tip:** send just the failing assertion, signature and contract for a second pass. A full redo can erase the first pass's savings.

### 3 · Fusion: investigate competing explanations

Turn Fusion on. Start with Standard for a first hypothesis. If the issue crosses components, try High with the same evidence in a fresh session. You select a tier, not a particular model inside Fusion.

```text
Build 41 passed locally; CI failed. Both logged commit abc. Local used
Python 3.12 and CI used 3.11. The dependency lock hash was not logged.
Give two plausible causes and one check that separates them.
Separate observed facts from hypotheses. Do not change anything.
```

**1C · Run [builds.py](examples/builds.py).** Read down lock-A, then compare both locks at 3.11. Ask Copilot which lock hash it would request next. This matrix simulates package requirements; it does not run two Python installations.

```bash
python 01-fusion/examples/builds.py
```

<!-- demo: builds.py -->

**Check:** only 3.11 with lock-A is incompatible. The real CI lock is still unknown. **Pro tip:** compare time and credits through an accepted diagnosis, not first-token speed. A persuasive root cause without a discriminating check is not a pass.

## Apply it at KUKA · One threshold or two defects?

**Handoff:** keep the missing-field check, the zero regression and the one-variable comparison. Apply them to invalid readings, threshold equality and replay order.

The KUKA spot-welding simulation team receives two inconsistent reports from one shift. Use the extraction habit for A–H, the bounded repair habit for the comparison, and the investigation habit for replay order. Why does L2 lose B in a three-row reproduction? Why does changing delivery order change the full report? Keep this lab read-only: the broken starter is evidence for Topic 03.

## Establish ground truth

```bash
cat 03-agent/ticket.json 01-fusion/cases.json 03-agent/service.py
python 03-agent/audit.py
```

Read each case as `[id, input, expected]`. Before asking a model, predict what Python does for B, D and F. B falls through because `>` excludes equality. D raises TypeError. F is `true`: Python compares it as 1 even though the contract forbids it. A solution that just adds `=` still fails.

![Shuffling the same shift changes the output, and the degraded feed wrongly passes](../assets/drift.png)

`01-fusion/shift.py` builds 2,000 base cycles, 100 corrections, 50 equivalent deliveries, two conflicts and two malformed corrections. Seeds 417 and 418 change arrival order, not facts. L1 reviews change from 161 to 157. The degraded feed adds ten invalid L2 winners yet the starter says PASS. **Do not ship a threshold-only patch.**

## Route with Fusion

In a new **Interactive** App session click the current model below the prompt. Switch **Copilot Fusion** on, select **Fusion Standard**, then click outside. Paste this prompt. Allow only reads of the named files. Time until the final answer, not the preview.

![Workshop decision guide for the App](../assets/fusion.png)

```text
Read only 03-agent/ticket.json, 01-fusion/cases.json and 03-agent/service.py.
Do not edit or run code. Predict the existing Python result (including exceptions)
and required label for A–H. Return CSV: id,actual,expected,AC. No prose.
```

Hover over the answer, then its **ⓘ** icon. Record the displayed main agent model, credits if exposed, seconds, and correct rows out of eight. This is not a complete subagent ledger. Reopen the model control, choose **Fusion High** and send this follow-up in the same conversation:

```text
Read 01-fusion/shift.py, 03-agent/pipeline.py and service.py in 03-agent.
Contrast seeds 417/418 using the audit output below. Trace L2 cycles 7, 13,
20 and 40. Explain why changing > to >= cannot make the report deterministic.
Propose an order-independent reducer and an invariant for the degraded gate.
Do not edit. Return evidence, not a patch. [Paste audit output]
```

**Decision:** Standard picks one model for routine classification. High is justified when a plausible fix crosses the parser, tests and report. Max is for an unresolved, high-impact design dispute, e.g. conflicting time units across three importers; do not spend it on CSV. Fast is not an App tier. The tier is not a permissions switch.

Fusion selects the pattern per request: **Single** runs once; **Cascade** has a judge accept or escalate a draft; **Critique** combines independent reviews before revision. You cannot force a pattern or pin MAI inside Fusion. Inspect any exposed timeline/model details; record “not shown” otherwise. Additional calls cost time and credits. Check for `type(ms) is int`, rejection of `False`, and the difference between 10 ms and 10 seconds. Never silently infer units.

**Score the review separately:** one point each for composite identity `(layout, cycle)`, max revision before validation, normalized tie collapse, conflict/invalid isolation and a per-layout gate. Reject any answer that averages conflicts or silently restores an older valid record. A global gate hides a local outage: 14/2,000 = 0.7% overall, but L2 alone reaches 12/1,000 = 1.2%.

## Pin MAI for repeatable tasks

Start a fresh App session for each comparison. Click the model control, switch **Copilot Fusion off**, hover over the current model and select **MAI Code 2 Flash**. Repeat the first prompt verbatim. Repeat with **MAI Code 2**. Check the selection each time: the App can remember your choice for future sessions. Keep files, reasoning effort where available, and output format identical. Fresh sessions avoid carrying over the answer; they do not guarantee a cold provider cache.

![Direct MAI model choices](../assets/mai.png)

Score against `A OK, B OK, C REVIEW, D TypeError, E OK, F OK, G OK, H TypeError` for the old code. Expected labels are the third column in `cases.json`. A row passes only if both columns match. Record `mode | correct/8 | seconds | credits | retries`. Never report the High follow-up as an identical benchmark.

Use Flash for schema-bound extraction, fixture expansion and summaries **with a deterministic check**. If any row fails, pass only the failing row, AC and signature to Code 2 for repair. Prefer Code 2 directly for nontrivial Python changes with clear scope; return to Fusion High for ambiguous interactions. Stop after one redo, then request human review. For a real decision repeat over multiple tickets and compare total credits including retries per accepted report plus elapsed time.

## Price a failed first pass

```bash
python 01-fusion/cost.py 12000 8000 2000
```

![Direct model costs and one full redo](../assets/cost.png)

The inputs are **uncached**, cached and output tokens, not total input plus cached again. Example GitHub rates in USD per million on 2026-12-16: Code 2 `0.50 / 0.025 / 2.50`; Flash `0.05 / 0.005 / 0.25`. Multiply each count by its rate, sum and divide by one million. These are promotional model costs, not your invoice or a Fusion quote.

Flash costs $0.001140 vs $0.011200. A full Code redo makes it **$0.012340**, more than starting with Code. At 20% full redos the mean is $0.003380; at about 89.8% the saving disappears. This assumes equal token volumes and no human cost. For Fusion sum actual billed calls, accounting for applicable discounts, not a guessed MAI rate.

**Handoff:** send the five invariants, not 2,154 raw rows, to the next reviewer. Keep the policy fixed and move the changing record to the end. Can the next shift reuse the expensive part of the prompt?

[App model picker](https://docs.github.com/en/copilot/how-tos/github-copilot-app/choose-a-model) · [Fusion mechanics](https://docs.github.com/en/copilot/concepts/models/copilot-fusion) · [Check current rates](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing) · [Next: cache](../02-cache/README.md)
