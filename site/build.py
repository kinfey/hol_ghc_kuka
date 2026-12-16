"""Build a bilingual static site from the eight learner guides."""
from pathlib import Path
import re
import shutil

import markdown

out = Path("_site")
out.mkdir(exist_ok=True)
for directory in ("assets", "slides"):
    shutil.copytree(directory, out / directory, dirs_exist_ok=True)
for file in ("style.css", "cell.svg", "lab.js"):
    shutil.copy(Path("site") / file, out)

labs = ["", "01-fusion", "02-cache", "03-agent"]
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
        nav = ""
        labels = tr(["Brief", "Fusion", "Prompt cache", "Custom agent"],
                    ["任务简报", "模型选择", "提示词缓存", "自定义智能体"])
        for i, path in enumerate(labs):
            url = base + tr("", "zh/") + (path + "/" if path else "")
            active = 'aria-current="page"' if number == i else ""
            nav += f'<a {active} href="{url}">{i:02}　{labels[i]}</a>'
        other = base + tr("zh/", "") + (lab + "/" if lab else "")
        clock = ["08:00 — 09:00", "08:00 — 08:20", "08:20 — 08:35", "08:35 — 09:00"][number]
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
<h1>{title}</h1><strong>{clock}　 /　 LEVEL 300</strong></div>
<img src="{base}cell.svg" alt="{tr('Simulated cell and the 10,000 ms review boundary','模拟工作站与 10000 毫秒复核边界')}"></section>
<main>{html}{chart}</main>
<footer>RD-417　 /　 {tr('Independent training scenario · synthetic data','独立教学案例 · 合成数据')}　 /　 <a href="https://github.com/kinfey/hol_ghc_kuka">GitHub ↗</a></footer>
<script src="{base}lab.js"></script></html>""")
