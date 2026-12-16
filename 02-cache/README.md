# Does Copilot reuse the shift dossier?

[Home](../README.md) · [简体中文](README.zh-CN.md) · **20–35 min / Level 300**

At 08:20 KUKA’s virtual commissioning team has a reporting incident, not just a slow prompt. Can reviewers reuse a long dossier across L1/L2 investigations without carrying yesterday’s verdict forward? Python remains the authority for production metrics. Here the model acts as an independent reviewer of conflicting revisions.

**Only GitHub Copilot models.** Drive the review in GitHub Copilot App. The Python instrument launches the signed-in GitHub Copilot CLI for measurable turns, not the desktop conversation itself. It neither calls vendor endpoints nor uses vendor keys. `--run` consumes Copilot quota. Work in pairs: one person measures Claude Haiku 5.5 and one GPT-5.6 Luna. Each lane sends nine prompts. No automatic retries.

## 1 · Design the control in the App (3 min)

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

## 2 · Collect real counters (5 min)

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

## 3 · Interpret the counterexample (4 min)

The instrument verifies `providerId=copilot`, the pinned model, no requested tools, one model call and the exact label. Copilot’s `--usage-output-file` supplies `modelMetrics[model].usage.cacheReadTokens` and `cacheWriteTokens`. A resumed session reports cumulative values on the verified CLI build. Subtract the previous snapshot; never add cumulative rows. Missing counters are not zeros. The API time field is not end-to-end wall time.

| Copilot capture · 2026-12-16 | Early D+A reads | Stable D+A reads | Resume D+A reads | Stable → resume writes |
|---|---:|---:|---:|---:|
| Claude Haiku 5.5 | 36,214 | 36,214 | 61,572 | 24,929 → 607 |
| GPT-5.6 Luna | 21,318 | 21,318 | 38,551 | 17,167 → 145 |

Moving the ID alone delivered **no observed extra reads** in fresh sessions. The first turn already had reads: Copilot adds instructions and tool context. Resuming showed more reads and fewer writes, but also changed history and prompt size. This is not proof of a guaranteed hit, a provider-specific breakpoint, or percentage savings. GPT’s early follow-ups took 4,291 API ms versus 4,427 resumed: extra reads did not beat every latency baseline.

## 4 · Decide how to run the review queue (3 min)

**Claude lane:** make revision precedence explicit, separate immutable rules from evidence with headings, and ask for a single verdict. Keep the same tool definitions. For **GPT**, name the output enum, put the priority rule before the examples, append only the new trace, and state that a previous answer is not evidence. Keep the measured prompts identical across models for the baseline; test wording changes in a separate run. Neither lane exposes direct control over vendor cache TTL or keys in this exercise.

In the App ask: `Compare D+A reads, writes and API milliseconds within each model. What would invalidate reuse? Recommend a session boundary for the next shift.` Accept only a recommendation that starts a new session on policy, permissions or project changes. For a rollout, alternate arm order over multiple independent shifts, track invalid answers and p95 latency, then compare actual charged credits per accepted verdict. Do not pool raw token counts across tokenizers.

**Abort conditions:** model mismatch, counters reset, multi-call answer or wrong label invalidates the batch. In an exploratory run GPT treated two equivalent r2 representations as a conflict. The measured baseline isolates that edge in the deterministic Lab 03 tests instead of treating a wrong answer as a saving.

[Copilot programmatic reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-programmatic-reference) · [Copilot pricing](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing) · [Next: release](../03-agent/README.md)
