"""Regenerate the bilingual guide graphics from the checked-in Copilot captures."""
from html import escape
import json
from pathlib import Path
import sys

sys.path[:0] = ["01-fusion", "02-cache"]
from benchmark import summary
from budget import batches
from delivery_cost import ledger


def render(name, headings, rows):
    height = 110 + 76 * len(rows)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}" '
             'font-family="Arial,Microsoft YaHei,sans-serif" font-size="23" fill="#23282f">',
             '<rect width="100%" height="100%" fill="#f5f6f7"/>']
    for col, title in enumerate(headings):
        x = 24 + 470 * col
        parts.append(f'<text x="{x}" y="43" font-weight="bold">{escape(title)}</text>')
        values = [row[col + 1] for row in rows]
        maximum = 100 if '%' in title else max(values)
        for i, (row, value) in enumerate(zip(rows, values)):
            y = 88 + i * 76
            color = "#ff5800" if col == 0 else "#34495e"
            label = row[0][col] if isinstance(row[0], tuple) else row[0]
            parts.append(f'<text x="{x}" y="{y}">{escape(label)}</text>'
                         f'<text x="{x+435}" y="{y}" text-anchor="end" font-weight="bold">{value:g}</text>'
                         f'<rect x="{x}" y="{y+10}" width="435" height="14" fill="#dfe3e6"/>'
                         f'<rect x="{x}" y="{y+10}" width="{435*value/maximum:.2f}" height="14" fill="{color}"/>')
    Path(f"assets/{name}-{lang}.svg").write_text("\n".join(parts + ["</svg>\n"]))


results = list(summary([json.loads(line) for line in Path("01-fusion/benchmark.jsonl").read_text().splitlines()]))
delivery = list(ledger([json.loads(line) for line in Path("01-fusion/delivery.jsonl").read_text().splitlines()]))
costs = list(batches())
roles = json.loads(Path("03-agent/handoff-results.json").read_text())
for lang in ("en", "zh"):
    zh = lang == "zh"
    render("credits", ("三项任务 · AI credits", "每份合格结果 · AI credits") if zh else
           ("Three tasks · AI credits", "Per accepted result · credits"),
           [(f"{label} · {len(passed)}/3", round(total, 4), round(unit, 4))
            for label, (_, passed, total, unit) in zip(["Flash", "Code 2", "Fusion"], delivery)])
    render("speed", ("耗时中位数 · 秒", "双列正确率 · %") if zh else
           ("Median elapsed · seconds", "Correct pairs · %"),
           [(label, wall / 1000, round(sum(scores) / 24 * 100, 1))
            for label, (_, scores, wall, _) in zip(["Flash", "Code 2", "Fusion"], results)])
    labels = ["新会话", "续接", "通用", "专用"] if zh else ["fresh", "resume", "common", "tailored"]
    render("budget", ("每千组 D+A · 美元", "每千次合格运维判断 · 美元") if zh else
           ("USD / 1k D+A batches", "USD / 1k correct IT decisions"),
           [((f"{model} · {labels[i%2]}", f"{model} · {labels[2+i%2]}"), round(costs[i][3], 3),
             round(costs[i+4][5], 3)) for i, model in enumerate(["Claude", "Claude", "GPT", "GPT"])])
    render("handoff", ("用户输入 · 字符", "API 耗时 · 秒") if zh else
           ("User input · characters", "API time · seconds"),
           [(label, len((Path("03-agent") / row["prompt"]).read_text().strip()), row["api_ms"]/1000)
            for label, row in zip(["默认 + 完整", "角色 + 完整", "角色 + 精简"] if zh else
                                  ["Default + full", "Role + full", "Role + short"], roles)])
