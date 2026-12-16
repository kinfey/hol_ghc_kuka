# The missing 10 seconds

[简体中文](README.zh-CN.md) · [Workshop site](https://kinfey.github.io/hol_ghc_kuka/) · **60 minutes / Level 300 / Python**

[English PowerPoint](slides/RD-417-EN.pptx) · [简体中文 PowerPoint](slides/RD-417-ZH.pptx) · Use Slide Show for click reveals. The deck is a reference, not a second hour of lectures.

At 08:00 a KUKA virtual commissioning team compares two layouts of a simulated automotive spot-welding cell. [KUKA iiQWorks.Sim](https://www.kuka.com/en-de/products/robot-systems/software/planning-project-engineering-service-safety/iiqworks-sim-robot-simulation-software) supports virtual process and cycle-time analysis. In this fictional downstream study, layout L1 produces A (9,999 ms), L2 produces B and C (10,000 and 10,001 ms), and D–H test the importer. These are normalized teaching records, not a KUKA export format.

The overnight report marks B as OK. That leaves only one L2 trace in the review queue instead of two. Use **GitHub Copilot App** to identify the discrepancy, reduce repeated context and release a corrected report before 09:00. Three valid traces are not enough to rank layouts.

> Independent training exercise inspired by [KUKA](https://www.kuka.com/). RD-417, the threshold and all records are fictional. This is not KUKA policy, a safety assessment or a controller interface. Never connect a robot or paste company data.

## Your shift

| Clock | Hands-on lab | Evidence to hand over |
|---|---|---|
| 00–20 | [01 · Fusion and MAI economics](01-fusion/README.md) | A–H verdicts, routing choice and redo cost |
| 20–35 | [02 · Prompt caching](02-cache/README.md) | Three prefix fingerprints and read counts per provider |
| 35–60 | [03 · From ticket to staging](03-agent/README.md) | MCP revision, red/green tests and a local JSON endpoint |

## Before the clock starts

Use a disposable clone on macOS or Linux with Git, curl, Python 3.11–3.14 (`python3` on PATH) and [GitHub Copilot App](https://docs.github.com/en/copilot/get-started/quickstart-copilot-app). Know Python tests and Copilot chat. Use an authorized account with the desktop App, Fusion, MAI and local MCP enabled. Each pair needs one driver and one reviewer. Copilot usage can consume credits; no provider API key, CLI or simulation license is needed for the core labs.

```bash
git clone https://github.com/kinfey/hol_ghc_kuka.git
cd hol_ghc_kuka
python3 -m venv .venv
source .venv/bin/activate
python --version
python 03-agent/check_mcp.py
```

Expect `stdio OK` and `RD-000 rejected`. In the App, sign in → **Sessions + → Open local folder** → select the clone. Inspect the repository before trusting it. Below the prompt choose **This computer → Current checkout → Interactive**. Use the same checkout throughout; stop earlier sessions before editing. New worktrees will not inherit uncommitted lab files. Open the model control and check availability. Run shell blocks in a terminal at the clone root with the environment activated. Reserve port 8417. The starter tests are **deliberately red**.

If a model is missing, use an approved alternative and mark the unavailable comparison N/A. If Copilot is unavailable, trace the cases by hand, run the offline probes and use the Lab 03 reference path. This rehearses the contract, not live routing. The selection diagrams are workshop aids; terminal screenshots show actual runs.

![Desktop session setup map](assets/setup.png)

## Acceptance at 09:00

Show why B changed, why F is not a number here, and why a warm prompt is not proof of a correct answer. The staged report must contain **1 OK, 2 REVIEW, 5 UNKNOWN**. GitHub Pages hosts only this guide; your report stays local.
