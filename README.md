# The missing 10 seconds

[简体中文](README.zh-CN.md) · [Workshop site](https://kinfey.github.io/hol_ghc_kuka/) · **60 minutes / Level 300 / Python**

[English PowerPoint](slides/RD-417-EN.pptx) · [简体中文 PowerPoint](slides/RD-417-ZH.pptx) · Use Slide Show for click reveals. The deck is a reference, not a second hour of lectures.

At 08:00 a KUKA virtual commissioning team compares two layouts of a simulated automotive spot-welding cell. [KUKA iiQWorks.Sim](https://www.kuka.com/en-de/products/robot-systems/software/planning-project-engineering-service-safety/iiqworks-sim-robot-simulation-software) supports virtual process and cycle-time analysis. In this fictional downstream study, layout L1 produces A (9,999 ms), L2 produces B and C (10,000 and 10,001 ms), and D–H test the importer. These are normalized teaching records, not a KUKA export format.

The overnight report marks B as OK. Worse, replaying the same **2,154 events** changes the review queue. The two adapters disagree on units, corrections arrive late and some revisions conflict. Use **GitHub Copilot App** to separate the boundary bug from delivery-order drift, measure context reuse through Copilot, and stop a degraded shift from replacing a good report. A–H are eight small contract checks, not the shift dataset.

> Independent training exercise inspired by [KUKA](https://www.kuka.com/). RD-417, the threshold and all records are fictional. This is not KUKA policy, a safety assessment or a controller interface. Never connect a robot or paste company data.

## Your shift

| Clock | Hands-on lab | Evidence to hand over |
|---|---|---|
| 00–20 | [01 · Fusion and MAI economics](01-fusion/README.md) | Two replay hashes, a root cause and redo costs |
| 20–35 | [02 · Prompt caching](02-cache/README.md) | R&D reviews L2 revisions while IT triages report API alerts. Compare Claude/GPT quality and cache counters. |
| 35–60 | [03 · From ticket to staging](03-agent/README.md) | Build a read-only custom agent first, then use `cycle` with two MCP tools, tests and human approval |

## Before the clock starts

Use a disposable clone on macOS or Linux with Git, Python 3.11–3.14 (`python3` on PATH) and [GitHub Copilot App](https://docs.github.com/en/copilot/get-started/quickstart-copilot-app). Know Python tests and Copilot chat. Enable the App, Fusion, MAI and local MCP. For Lab 02, check availability of Claude Haiku 5.5 and GPT-5.6 Luna. Only optional live counter collection needs a signed-in [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli) with `--usage-output-file` (verified on 1.0.127). Copilot usage consumes quota. No vendor key or simulation license. Pair up by desk and compare two prompt styles on the same model.

```bash
git clone https://github.com/kinfey/hol_ghc_kuka.git
cd hol_ghc_kuka
python3 -m venv .venv
source .venv/bin/activate
python --version
python 03-agent/check_mcp.py
```

Expect `stdio OK` and `RD-000 rejected`. In the App, sign in → **Sessions + → Open local folder** → select the clone. Inspect the repository before trusting it. Below the prompt choose **This computer → Current checkout → Interactive**. Use the same checkout throughout; stop earlier sessions before editing. New worktrees will not inherit uncommitted lab files. Open the model control and check availability. Run shell blocks in a terminal at the clone root with the environment activated. Reserve port 8417. The starter tests are **deliberately red**.

If access is missing, label the live result N/A and analyze the supplied Copilot capture instead. Selection diagrams are workshop aids; terminal screenshots show actual runs.

![Desktop session setup map](assets/setup.png)

## Acceptance at 09:00

Both replay orders must match digest `a828e6f4559c…`. Each layout has 998 valid cycles and two quarantines. L1/L2 have **158/264 reviews** and p95 **10,068/10,133 ms**. A simulated L2 outage must block publication. GitHub Pages serves the guide; your staged report stays local.
