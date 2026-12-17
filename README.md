# GitHub Copilot: the cost of an accepted change

[简体中文](README.zh-CN.md) · [Field guide](https://kinfey.github.io/hol_ghc_kuka/) · **Three independent deep dives · No setup**

**Presenter materials** — [66 slides with 14 charts and speaker notes](slides/Copilot-Live-EN.pptx) · [One-page prompt card](slides/Copilot-Card-EN.pdf) · [简体中文](slides/Copilot-Live-ZH.pptx)

**The cheapest model left one deliverable unfinished.** Compare nine metered CLI calls across source analysis, replay and release handoff. Then change the assumptions live: [when does cache reuse cost more?](https://kinfey.github.io/hol_ghc_kuka/02-cache/#prefix-cost) · [how many returned PRs pay for a custom agent?](https://kinfey.github.io/hol_ghc_kuka/03-agent/#team-cost)

![Actual AI credits per batch and accepted artifact](assets/credits-en.svg)

| Choose a topic | Decision to take away | KUKA case |
|---|---|---|
| [01 · MAI Code 2, Flash and Fusion](01-fusion/README.md) | Pin a model or route dynamically? Delegate a test or a multi-file fix? Compare the App and cloud agent. | Separate the 10-second defect from replay drift. |
| [02 · Prompt engineering and cache](02-cache/README.md) | Compare Claude and GPT on the same evidence. Decide what to reuse, reset and measure. | An unrelated service reports during an API gap. |
| [03 · Custom agents, Markdown and MCP](03-agent/README.md) | Separate standing instructions, a role, live evidence and human authority. | A passing global metric hides a failing layout. |

Start with an engineering decision, not a product tour. The first 57 slides cover advanced trade-offs; the final nine are optional examples. Metered credits, rate-based estimates and hypothetical team savings are deliberately separate. The KUKA reporting scenario is fictional.

<!-- card-start -->
## Three prompts to try tomorrow

### 1 · Before a fix, ask for the case it will miss

```text
Python currently returns REVIEW if ms > 10000, else OK. Only nonnegative
integers are valid; invalid inputs including booleans require UNKNOWN.
Review starts at 10000. Without editing,
show current vs required results for 9999, 10000, 10001 and True.
Give one counterexample that still fails after changing > to >=.
```

**Check:** `True` still becomes OK instead of UNKNOWN. Start with MAI Code 2 Flash for a small table you can verify. Use Code 2 for a bounded repair. Try Fusion High when the question spans imports and reporting. **Pro tip:** give a second reviewer the rule and the evidence before showing the proposed fix. Compare time to an accepted answer, including retries.

### 2 · Give Copilot permission to say “unknown”

```text
Assess prod report-api only. Escalate after two consecutive bad minutes.
Bad = p95 ≥ 800 ms or errors ≥ 2%. 08:04 API errors 2%; 08:05 render-worker
errors 4%; 08:06 API p95 930 ms. Identify missing evidence before deciding.
If the API minutes are not consecutive, return UNKNOWN and one next check.
```

**Check:** request the missing 08:05 API sample. Do not substitute the worker. **Pro tip:** keep the rule stable and append fresh evidence. With Claude, contrast two near-identical examples; with GPT, try an ordered rule without examples first. In our recorded IT run both tailored prompts read more cached tokens yet scored 3/4 instead of 4/4. Reuse is not accuracy.

### 3 · Test a reviewer before giving it write access

```text
Act as a read-only reviewer. Require a ticket revision and a quoted rule.
If either is missing, return BLOCKED and name the missing input.
Otherwise propose one test and stop. Do not edit or deploy.
Ticket RD-417: “Review starts at 10000 ms.”
```

**Check:** the revision is missing. Then supply revision 3 and expect a boundary test, not a release. **Pro tip:** put a shared convention in `.github/copilot-instructions.md`, a repeatable role in `.github/agents/reviewer.agent.md`, and current facts behind a read-only MCP tool. Text alone does not enforce permissions.

**Try one change on three similar tasks.** Record minutes including review, corrections and whether the result passed. Keep the habit only if quality holds. Use synthetic or approved data.
<!-- card-end -->

## Optional reference · source, examples and demonstrations

[Technical appendix](slides/RD-417-EN.pptx) · [简体中文技术附录](slides/RD-417-ZH.pptx)

Each topic includes three App examples with runnable Python, an expected result and a changed input. On Pages expand **Show Python and recorded output**. The nine scripts use the standard library and never call a model.

| Topic | A | B | C |
|---|---|---|---|
| [01 · Models](01-fusion/README.md) | [Extract owners](01-fusion/examples/owners.py) | [Keep zero](01-fusion/examples/count.py) | [Compare CI environments](01-fusion/examples/builds.py) |
| [02 · Prompts](02-cache/README.md) | [Order revisions](02-cache/examples/orders.py) | [Triage](02-cache/examples/triage.py) | [Build approvals](02-cache/examples/approvals.py) |
| [03 · Agents](03-agent/README.md) | [Release notes](03-agent/examples/notes.py) | [CSV round trip](03-agent/examples/roundtrip.py) | [Ticket lookup checks](03-agent/examples/revision.py) |

At 08:00 a KUKA virtual commissioning team compares two layouts of a simulated automotive spot-welding cell. [KUKA iiQWorks.Sim](https://www.kuka.com/en-de/products/robot-systems/software/planning-project-engineering-service-safety/iiqworks-sim-robot-simulation-software) supports virtual process and cycle-time analysis. In this fictional downstream study, layout L1 produces A (9,999 ms), L2 produces B and C (10,000 and 10,001 ms), and D–H test the importer. These are normalized teaching records, not a KUKA export format.

The overnight report marks B as OK. Worse, replaying the same **2,154 events** changes the review queue. The two adapters disagree on units, corrections arrive late and some revisions conflict. Use **GitHub Copilot App** to separate the boundary bug from delivery-order drift, measure context reuse through Copilot, and stop a degraded shift from replacing a good report. A–H are eight small contract checks, not the shift dataset.

> Independent training exercise inspired by [KUKA](https://www.kuka.com/). RD-417, the threshold and all records are fictional. This is not KUKA policy, a safety assessment or a controller interface. Never connect a robot or paste company data.

## Optional setup for reproducing the examples

Use a disposable clone on macOS or Linux with Git, Python 3.11–3.14 (`python3` on PATH) and [GitHub Copilot App](https://docs.github.com/en/copilot/get-started/quickstart-copilot-app). Know Python tests and Copilot chat. Enable the App, Fusion, MAI and local MCP. For Topic 02, check availability of Claude Haiku 5.5 and GPT-5.6 Luna. Only optional live counter collection needs a signed-in [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli) with `--usage-output-file` (verified on 1.0.127). Copilot usage consumes quota. No vendor key or simulation license. Pair up by desk and compare two prompt styles on the same model.

```bash
git clone https://github.com/kinfey/hol_ghc_kuka.git
cd hol_ghc_kuka
python3 -m venv .venv
source .venv/bin/activate
python --version
python 03-agent/check_mcp.py
```

Before Topic 03, create a clean practice copy for the instructions and agent profile. Run this from the clone root. Open the printed folder separately in the App for 3A–3B, then switch back to the original clone for 3C. Keep the original terminal at the clone root.

```bash
practice=$(mktemp -d) && git clone --local . "$practice" && echo "$practice"
```

Expect `stdio OK` and `RD-000 rejected`. In the App, sign in → **Sessions + → Open local folder** → select the clone. Inspect the repository before trusting it. Below the prompt choose **This computer → Current checkout → Interactive**. Use the same checkout throughout; stop earlier sessions before editing. New worktrees will not inherit uncommitted lab files. Open the model control and check availability. Run shell blocks in a terminal at the clone root with the environment activated. Reserve port 8417. The starter tests are **deliberately red**.

If access is missing, label the live result N/A and analyze the supplied Copilot capture instead. Selection diagrams are workshop aids; terminal screenshots show actual runs.

![Desktop session setup map](assets/setup.png)

## Acceptance at 09:00

Both replay orders must match digest `a828e6f4559c…`. Each layout has 998 valid cycles and two quarantines. L1/L2 have **158/264 reviews** and p95 **10,068/10,133 ms**. A simulated L2 outage must block publication. GitHub Pages serves the guide; your staged report stays local.
