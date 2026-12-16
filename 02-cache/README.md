# One policy, three different traces

[Home](../README.md) · [简体中文](README.zh-CN.md) · **20–35 min / Level 300**

At 08:20 the KUKA team wants a review note for each simulated spot-welding cycle. L1 and L2 share a rulebook but have different trace IDs. Can the team avoid processing that rulebook repeatedly **without returning a previous verdict**? Use A (9999), B (10000) and D (null) from the first lab.

## 1 · Predict the first divergence (3 min)

Start an App session, select Flash or Fusion Standard below the prompt, and send the following. Check the answer against `policy`, `examples`, `payload` and `send`. The 300 synthetic examples make the shared context long enough to explore prefix reuse. In production, eliminate unnecessary examples first. For this simple numeric decision use Python, not an LLM; this probe isolates the cost of a hypothetical explanation pipeline.

```text
Read only 02-cache/probe.py. Trace A and B with and without --early-id.
Name the first different field, the cache boundary and the usage field
for each provider. Do not run code, read the environment or call an API.
```

```text
Control:    id=A | rules | examples | id=A cycle_ms=9999
            id=B | rules | examples | id=B cycle_ms=10000
Treatment:  rules | examples | id=A cycle_ms=9999
            rules | examples | id=B cycle_ms=10000
```

The control deliberately duplicates the ID at the front. A prefix cache cannot skip over that difference. Keep instructions, tool schemas and their order, examples and output schema stable. Append record data, timestamps and trace IDs last. Version a changed policy deliberately; never reuse a stale policy just to improve hits.

## 2 · Compare both providers (5 min)

```bash
python 02-cache/probe.py anthropic --early-id
python 02-cache/probe.py anthropic
python 02-cache/probe.py openai --early-id
python 02-cache/probe.py openai
```

![Early IDs cause misses; stable prefixes allow reuse in the fixture](../assets/cache.png)

Read the eight-character hash as a fingerprint of the **local prefix string**, not a vendor cache key. For both controls expect three different hashes and `read=0,0,0`. Both treatments repeat `5955986b` and simulate `read=0,2048,2048`. Labels remain `OK, REVIEW, UNKNOWN`. The fixture supplies labels and counts; it measures neither inference quality nor latency. Two of three requests hit; 4096 of 6144 **modeled prefix** tokens are read. Real traffic includes suffixes, so request and token hit rates can differ.

## 3 · Audit the request boundary (4 min)

| Question | Anthropic Messages | OpenAI Responses |
|---|---|---|
| What is stable? | Tools → system → messages. The last static system block has `cache_control: {"type":"ephemeral"}`. | On `gpt-4.1-mini`, keep a complete developer message first and put changing input in a separate user message. |
| What enables reuse? | Explicit breakpoint through the marked block. Default 5-minute TTL; 1 hour is optional and costs more. | Automatic matching on this model. Stable `prompt_cache_key` helps routing, not content matching. No per-record key. |
| How to verify? | Inspect `usage.cache_creation_input_tokens`, `cache_read_input_tokens` and ordinary `input_tokens` separately. | `usage.input_tokens_details.cached_tokens` is **part of** `input_tokens`. A dash in the probe means no separate write counter used. |
| What can fail? | A short prefix, changed tools or expired entry. Sonnet 4.6 needs at least 1,024 cacheable tokens on the direct API. | Too little common context, eviction or routing pressure. Minimums and write options vary by model; do not transfer these settings to newer models blindly. |

Compare **input only** for three fully shared 2,048-token prefixes, ignoring suffixes. At illustrative Claude 5-minute multipliers, three writes cost `3 × 1.25 = 3.75` base units, no cache costs 3, one write and two reads cost `1.25 + 2 × 0.10 = 1.45`. A single write with no reuse costs extra. For the selected OpenAI model price ordinary input as total minus reads, then add reads at the cached rate. On models that charge explicit writes, separate those too. Output is generated and billed anew. These API fields do not configure Copilot Fusion.

## 4 · Falsify the result (3 min)

Change the first word of the static policy **only for B** in the loop before `payload`: insert `if ticket == "B": prefix = "v2 " + prefix`. Run both treatments again. Expect fixture reads `0,0,2048`: D returns to A’s prefix. Remove your line. If all three now miss, check that you did not change the shared policy on every iteration.

Optional, outside the timed path: only with authorized provider accounts and an approved secret manager injecting `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`, append `--live` to a command above. Each run sends three paid synthetic requests. Run sequentially, hold model and configuration fixed, compare labels and reported reads. A warm first call or zero reads are possible; check length, versions, TTL and previous traffic before claiming savings. Never paste keys into chat or commit them.

[Anthropic caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [OpenAI caching](https://developers.openai.com/api/docs/guides/prompt-caching) · [Next: release](../03-agent/README.md)
