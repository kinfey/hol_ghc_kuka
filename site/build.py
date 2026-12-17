"""Build a bilingual static site from the eight learner guides."""
from pathlib import Path
from html import escape
import json
import re
import shutil
import subprocess
import sys

import markdown

sys.path.insert(0, str(Path("02-cache").resolve()))
from review import answers, turns

out = Path("_site")
out.mkdir(exist_ok=True)
for directory in ("assets", "slides"):
    shutil.copytree(directory, out / directory, dirs_exist_ok=True)
for folder, files in {
    "01-fusion": ["mai-capture.json", "cases.json", "score_mai.py", "benchmark.py", "benchmark.jsonl",
                  "delivery_cost.py", "delivery.jsonl"],
    "02-cache": ["budget.py", "copilot-2026-12-16.json", "ops-2026-12-16.json"],
    "03-agent": ["handoff.agent.md", "handoff.txt", "handoff-short.txt", "handoff-results.json"],
}.items():
    (out / folder).mkdir(exist_ok=True)
    for name in files:
        shutil.copy(Path(folder) / name, out / folder)
for file in ("style.css", "cell.svg", "lab.js", "review.js"):
    shutil.copy(Path("site") / file, out)

practice = {}
for scenario in ("code", "ops"):
    practice[scenario] = {
        "messages": {style: [prompt for _, _, _, prompt in turns(style, scenario)]
                     for style in ("common", "claude", "gpt")},
        "answers": list(answers(scenario).values()),
        "cases": list(answers(scenario)),
    }
practice_json = json.dumps(practice).replace("<", "\\u003c")

labs = ["", "01-fusion", "02-cache", "03-agent"]
examples = {}
for lab in labs[1:]:
    guide = (Path(lab) / "README.md").read_text()
    for name in re.findall(r"<!-- demo: ([a-z]+\.py) -->", guide):
        script = Path(lab) / "examples" / name
        result = subprocess.run([sys.executable, "-I", str(script)], check=True,
                                stdout=subprocess.PIPE, text=True, timeout=10)
        examples[script] = (script.read_text(), result.stdout)
        target = out / script
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(script, target)

for zh in (False, True):
    def tr(en, cn):
        return cn if zh else en

    for number, lab in enumerate(labs):
        filename = tr("README.md", "README.zh-CN.md")
        src = Path(lab) / filename
        dest = out / tr("", "zh") / lab
        dest.mkdir(parents=True, exist_ok=True)
        base = "../" * (int(zh) + bool(lab)) or "./"
        lang = tr("en", "zh-CN")
        title, body = src.read_text().split("\n", 1)
        title = title[2:]
        html = markdown.markdown(body, extensions=["tables", "fenced_code"])
        if "<!-- calculator -->" in html:
            team = number == 3
            fields = ([
                ("volume", "PRs / month", "每月 PR 数", 100),
                ("before", "Returns before (%)", "原退回率（%）", 20),
                ("after", "Returns after (%)", "新退回率（%）", 8),
                ("minutes", "Minutes / return", "每次退回分钟", 5),
                ("upkeep", "Maintenance min / month", "每月维护分钟", 45),
                ("hourly", "Labor USD / hour", "每小时人工美元", 60),
                ("credits", "Extra credits / PR", "每个 PR 新增额度", 0.6),
            ] if team else [
                ("prefix", "Stable input tokens", "固定输入 token", 10000),
                ("turns", "Requests", "请求次数", 10),
                ("hits", "Full reads after first write", "首写后完整读取次数", 9),
                ("fresh", "New tokens / request", "单次新增输入", 200),
                ("output", "Output tokens / request", "单次输出 token", 300),
            ])
            inputs = "".join(f'<label>{tr(en, cn)}<input name="{key}" type="number" required min="0" '
                             f'step="{"any" if team and key != "volume" else "1"}" value="{value}"></label>'
                             for key, en, cn, value in fields)
            html = html.replace("<!-- calculator -->",
                f'<div class="calculator" data-kind="{"team" if team else "cache"}">{inputs}'
                '<output aria-live="polite"></output></div>')

        def link(match):
            path = match[1]
            if path.startswith("https:"):
                return match[0]
            target = (src.parent / path).resolve().relative_to(Path.cwd())
            if target.name.startswith("README"):
                target = Path("zh" if "zh-CN" in target.name else "") / target.parent / "index.html"
            return f'="{base}{target}"'

        html = re.sub(r'(?<=href)="([^"]+)"|(?<=src)="([^"]+)"', lambda m: link(m) if m[1]
                      else f'="{base}assets/{Path(m[2]).name}"', html)
        html = html.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")

        def show_example(match):
            code, output = examples[src.parent / "examples" / match[1]]
            return (f'<details class="demo"><summary>{tr("Show Python and recorded output", "展开 Python 代码与实跑结果")}</summary>'
                    f'<pre><code>{escape(code)}</code></pre>'
                    f'<strong>{tr("Python output at site build · not a Copilot response", "网站构建时的 Python 输出 · 非 Copilot 回答")}</strong>'
                    f'<pre><code>{escape(output)}</code></pre></details>')

        html = re.sub(r"<!-- demo: ([a-z]+\.py) -->", show_example, html)
        if number == 2:
            panel = f"""<div id="practice">
<strong>{tr('Prompt workbench · copy into Copilot App', '提示词工作台 · 复制到 Copilot App')}</strong>
<div class="choices"><label>{tr('Scenario','场景')} <select id="scenario"><option value="code">{tr('Code review','研发复核')}</option><option value="ops">{tr('IT operations','IT 运维')}</option></select></label>
<label>{tr('Model','模型')} <select id="family"><option value="claude">Claude Haiku 5.5</option><option value="gpt">GPT-5.6 Luna</option></select></label>
<label>{tr('Prompt','提示策略')} <select id="arm"><option value="common">{tr('Common','通用基线')}</option><option value="specific">{tr('Model-specific','模型专用')}</option></select></label>
<label>{tr('Turn','回合')} <select id="turn"></select></label></div>
<p id="boundary" aria-live="polite"></p><pre><code id="prompt"></code></pre>
<label>{tr('Paste only the synthetic JSON response for local grading.','仅粘贴合成案例的 JSON 回答，在本地评分。')}<textarea id="response" rows="3" spellcheck="false"></textarea></label>
<output aria-live="polite" id="score"></output>
<details><summary>{tr('Reveal the reviewed answer','展开参考结果')}</summary><pre><code id="answer"></code></pre></details>
</div><script type="application/json" id="practice-data">{practice_json}</script><script defer src="{base}review.js"></script>"""
            html = html.replace("<!-- workbench -->", panel)
        nav = ""
        labels = tr(["Field guide", "MAI & Fusion", "Prompts & cache", "Agents & MCP"],
                    ["专题导览", "MAI 与 Fusion", "提示词与缓存", "智能体与 MCP"])
        for i, path in enumerate(labs):
            url = base + tr("", "zh/") + (path + "/" if path else "")
            active = 'aria-current="page"' if number == i else ""
            nav += f'<a {active} href="{url}">{i:02}　{labels[i]}</a>'
        other = base + tr("zh/", "") + (lab + "/" if lab else "")
        banner = (tr("ADVANCED PRACTICE　 /　 FIELD GUIDE", "进阶实践　 /　 技术专题") if number
                  else tr("THREE DEEP DIVES　 /　 NO SETUP", "三个进阶专题　 /　 无需安装"))
        chart = ""
        if number == 1:
            chart = f"""<aside><strong>{tr("Model cost · USD per 1,000 attempts or workflows","模型成本 · 每千次尝试或流程（美元）")}</strong>
            <div>Flash <meter min="0" max="12.34" value="1.14"></meter> 1.14</div>
            <div>Code 2 <meter min="0" max="12.34" value="11.20"></meter> 11.20</div>
            <div>Flash + Code <meter min="0" max="12.34" value="12.34"></meter> 12.34</div></aside>"""
        (dest / "index.html").write_text(f"""<!doctype html>
<html lang="{lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · RD-417</title><link rel="stylesheet" href="{base}style.css">
<header><b>RD<span>/</span>417</b><a href="{other}" lang="{tr('zh-CN','en')}">{tr('简体中文','English')}</a></header>
<nav>{nav}</nav><section><div><small>KUKA　 /　 {tr('VIRTUAL COMMISSIONING','虚拟调试')}　 +　 GitHub Copilot App</small>
<h1>{title}</h1><strong>{banner}</strong></div>
<img src="{base}cell.svg" alt="{tr('Simulated cell and the 10,000 ms review boundary','模拟工作站与 10000 毫秒复核边界')}"></section>
<main>{html}{chart}</main>
<footer>RD-417　 /　 {tr('Independent training scenario · synthetic data','独立教学案例 · 合成数据')}　 /　 <a href="https://github.com/kinfey/hol_ghc_kuka">GitHub ↗</a></footer>
<script src="{base}lab.js"></script></html>""")
