# Choose a model by the work you can verify

[English home](../README.md) · [简体中文](README.zh-CN.md) · **Hands-on · 00–20 min / Level 300**

## 0 · Best practices: three model decisions (3 min)

From the clone root, open a fresh Copilot App Interactive session per example. Send the prompt before running the Python reference in a terminal. Record `model / prediction / actual / correction`. For a timed group, split A–C across three people, then share results. The runs below check behavior, not model speed or cost.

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

The KUKA spot-welding simulation team receives two inconsistent reports from one shift. Use the extraction habit for A–H, the bounded repair habit for the comparison, and the investigation habit for replay order. Why does L2 lose B in a three-row reproduction? Why does changing delivery order change the full report? Keep this lab read-only: the broken starter is evidence for Lab 03.

## 1 · Establish ground truth (2 min)

```bash
cat 03-agent/ticket.json 01-fusion/cases.json 03-agent/service.py
python 03-agent/audit.py
```

Read each case as `[id, input, expected]`. Before asking a model, predict what Python does for B, D and F. B falls through because `>` excludes equality. D raises TypeError. F is `true`: Python compares it as 1 even though the contract forbids it. A solution that just adds `=` still fails.

![Shuffling the same shift changes the output, and the degraded feed wrongly passes](../assets/drift.png)

`01-fusion/shift.py` builds 2,000 base cycles, 100 corrections, 50 equivalent deliveries, two conflicts and two malformed corrections. Seeds 417 and 418 change arrival order, not facts. L1 reviews change from 161 to 157. The degraded feed adds ten invalid L2 winners yet the starter says PASS. **Do not ship a threshold-only patch.**

## 2 · Route with Fusion (5 min)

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

## 3 · Pin MAI for repeatable tasks (5 min)

Start a fresh App session for each comparison. Click the model control, switch **Copilot Fusion off**, hover over the current model and select **MAI Code 2 Flash**. Repeat the first prompt verbatim. Repeat with **MAI Code 2**. Check the selection each time: the App can remember your choice for future sessions. Keep files, reasoning effort where available, and output format identical. Fresh sessions avoid carrying over the answer; they do not guarantee a cold provider cache.

![Direct MAI model choices](../assets/mai.png)

Score against `A OK, B OK, C REVIEW, D TypeError, E OK, F OK, G OK, H TypeError` for the old code. Expected labels are the third column in `cases.json`. A row passes only if both columns match. Record `mode | correct/8 | seconds | credits | retries`. Never report the High follow-up as an identical benchmark.

Use Flash for schema-bound extraction, fixture expansion and summaries **with a deterministic check**. If any row fails, pass only the failing row, AC and signature to Code 2 for repair. Prefer Code 2 directly for nontrivial Python changes with clear scope; return to Fusion High for ambiguous interactions. Stop after one redo, then request human review. For a real decision repeat over multiple tickets and compare total credits including retries per accepted report plus elapsed time.

## 4 · Price a failed first pass (5 min)

```bash
python 01-fusion/cost.py 12000 8000 2000
```

![Direct model costs and one full redo](../assets/cost.png)

The inputs are **uncached**, cached and output tokens, not total input plus cached again. Example GitHub rates in USD per million on 2026-12-16: Code 2 `0.50 / 0.025 / 2.50`; Flash `0.05 / 0.005 / 0.25`. Multiply each count by its rate, sum and divide by one million. These are promotional model costs, not your invoice or a Fusion quote.

Flash costs $0.001140 vs $0.011200. A full Code redo makes it **$0.012340**, more than starting with Code. At 20% full redos the mean is $0.003380; at about 89.8% the saving disappears. This assumes equal token volumes and no human cost. For Fusion sum actual billed calls, accounting for applicable discounts, not a guessed MAI rate.

**Handoff:** send the five invariants, not 2,154 raw rows, to the next reviewer. Keep the policy fixed and move the changing record to the end. Can the next shift reuse the expensive part of the prompt?

[App model picker](https://docs.github.com/en/copilot/how-tos/github-copilot-app/choose-a-model) · [Fusion mechanics](https://docs.github.com/en/copilot/concepts/models/copilot-fusion) · [Check current rates](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing) · [Next: cache](../02-cache/README.md)
