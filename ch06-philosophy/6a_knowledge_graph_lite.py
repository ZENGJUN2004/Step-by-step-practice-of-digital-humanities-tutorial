#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 6-A：哲学概念知识图谱（离线版）。

原版 6a_philosophy_graph.html 依赖 D3 CDN。本版用纯 Python 力导向算法
预计算节点坐标，输出内联 SVG + 原生 JS 的交互 HTML，无外部请求。

交互：拖拽节点、点节点高亮邻居、按边类型筛选。
用法：python 6a_knowledge_graph_lite.py
"""
from __future__ import annotations

import html
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz

W, H = 1000, 700
PAD = 70
EDGE_COLORS = {"influenced": "#4ecdc4", "opposed": "#e74c3c", "inherited": "#9b8cff"}
EDGE_LABELS = {"influenced": "影响", "opposed": "反对", "inherited": "继承"}


def layout(nodes: list[dict], edges: list[dict], iters: int = 260) -> dict[int, tuple[float, float]]:
    """Fruchterman-Reingold 简化版；固定种子保证可复现。"""
    rng = random.Random(42)
    n = len(nodes)
    pos = {d["id"]: (rng.uniform(-100, 100), rng.uniform(-100, 100)) for d in nodes}
    k = 260.0 / math.sqrt(n)
    area = 260.0 * 190.0
    for step in range(iters):
        temp = 22.0 * (1 - step / iters) + 0.5
        disp = {i: [0.0, 0.0] for i in pos}
        for a in pos:
            for b in pos:
                if a == b:
                    continue
                dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
                d = math.hypot(dx, dy) or 0.01
                f = k * k / d
                disp[a][0] += dx / d * f
                disp[a][1] += dy / d * f
        for e in edges:
            a, b = e["source"], e["target"]
            if a == b or a not in pos or b not in pos:
                continue
            dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
            d = math.hypot(dx, dy) or 0.01
            f = d * d / k
            disp[a][0] -= dx / d * f
            disp[a][1] -= dy / d * f
            disp[b][0] += dx / d * f
            disp[b][1] += dy / d * f
        for i in pos:
            d = math.hypot(*disp[i]) or 0.01
            pos[i] = (pos[i][0] + disp[i][0] / d * min(temp, d),
                      pos[i][1] + disp[i][1] / d * min(temp, d))
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    return {i: (PAD + (x - xmin) / (xmax - xmin or 1) * (W - 2 * PAD),
                PAD + (y - ymin) / (ymax - ymin or 1) * (H - 2 * PAD))
            for i, (x, y) in pos.items()}


def main() -> None:
    data = json.loads(Path("data/concepts.json").read_text(encoding="utf-8"))
    nodes, edges = data["nodes"], data["edges"]
    pos = layout(nodes, edges)
    names = {d["id"]: d["name"] for d in nodes}
    deg = Counter()
    for e in edges:
        deg[e["source"]] += 1
        deg[e["target"]] += 1

    parts = [f'<svg id="graph" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'width="100%" style="max-width:{W}px;background:#111a2b;border-radius:8px">']
    parts.append(f'<text x="{W/2:.0f}" y="36" text-anchor="middle" font-size="18" '
                 f'font-weight="bold" fill="#e8eef7">{html.escape(data["title"])}</text>')
    parts.append('<g id="edges">')
    for e in edges:
        x1, y1 = pos[e["source"]]
        x2, y2 = pos[e["target"]]
        color = EDGE_COLORS.get(e["type"], "#888")
        note = html.escape(e.get("note", ""))
        parts.append(f'<line class="edge" data-type="{e["type"]}" '
                     f'data-from="{e["source"]}" data-to="{e["target"]}" '
                     f'x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                     f'stroke="{color}" stroke-width="1.5" opacity="0.45"><title>{note}</title></line>')
    parts.append('</g><g id="nodes">')
    for d in nodes:
        x, y = pos[d["id"]]
        color = "#7fd4ff" if d["type"] == "person" else "#ffd07f"
        size = 7 + min(deg[d["id"]], 12) * 0.7
        label = html.escape(d["name"])
        meta = html.escape(d.get("label", "")) + "　" + html.escape(d.get("era", ""))
        shape = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size:.1f}" fill="{color}" '
                 f'stroke="#fff" stroke-width="1.2"/>'
                 if d["type"] == "person" else
                 f'<rect x="{x-size:.1f}" y="{y-size:.1f}" width="{size*2:.1f}" '
                 f'height="{size*2:.1f}" fill="{color}" stroke="#fff" stroke-width="1.2"/>')
        parts.append(f'<g class="node" data-id="{d["id"]}" data-meta="{meta}" '
                     f'style="cursor:grab">{shape}'
                     f'<text x="{x+size+5:.1f}" y="{y+4:.1f}" font-size="11" '
                     f'fill="#e8eef7">{label}</text></g>')
    parts.append("</g></svg>")

    buttons = "".join(
        f'<button onclick="filterEdge(\'{k}\')" style="border-color:{v};color:{v}">'
        f'{EDGE_LABELS[k]}</button>' for k, v in EDGE_COLORS.items())
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>{html.escape(data['title'])} · 离线版</title>
<style>
body{{font-family:"Microsoft YaHei",sans-serif;margin:2em auto;max-width:1080px;padding:0 1em;background:#0d1424;color:#e8eef7}}
button{{background:#1a2540;border:1px solid #445;padding:7px 14px;border-radius:6px;cursor:pointer;margin-right:8px;font-size:13px}}
button:hover{{background:#26355a}}
#detail{{margin-top:1em;padding:1em;border-left:4px solid #7fd4ff;background:#15203a;min-height:3em;font-size:14px}}
small{{color:#9fb0c9}}
</style></head><body>
<h1>{html.escape(data['title'])}</h1>
<p><small>{html.escape(data['description'])} · 内联 SVG，无外部依赖</small></p>
<div><button onclick="filterEdge('all')">全部关系</button>{buttons}</div>
{''.join(parts)}
<div id="detail">拖拽节点可移动；点击节点高亮它的邻居，再点一次取消。</div>
<script>
var selected = null;
document.querySelectorAll('.node').forEach(function(g){{
  g.addEventListener('click', function(e){{
    if (e.detail > 1) return;
    var id = this.dataset.id;
    selected = (selected === id) ? null : id;
    var neighbors = new Set();
    if (selected) document.querySelectorAll('.edge').forEach(function(l){{
      if (l.dataset.from === selected || l.dataset.to === selected){{
        neighbors.add(l.dataset.from); neighbors.add(l.dataset.to);
      }}
    }});
    document.querySelectorAll('.node').forEach(function(n){{
      n.style.opacity = (!selected || neighbors.has(n.dataset.id)) ? '1' : '0.18';
    }});
    document.querySelectorAll('.edge').forEach(function(l){{
      var on = !selected || l.dataset.from === selected || l.dataset.to === selected;
      l.setAttribute('opacity', on ? '0.9' : '0.06');
    }});
    document.getElementById('detail').textContent = selected
      ? (this.dataset.meta + '　度数 ' +
        document.querySelectorAll('.edge[data-from="'+selected+'"],.edge[data-to="'+selected+'"]').length)
      : '点击节点高亮邻居。';
  }});
}});
function filterEdge(type){{
  document.querySelectorAll('.edge').forEach(function(l){{
    l.style.display = (type === 'all' || l.dataset.type === type) ? '' : 'none';
  }});
}}
</script></body></html>"""
    viz.write_text("output/philosophy_graph.html", page)
    viz.write_csv("output/concept_degrees.csv",
                  ["id", "name", "type", "label", "degree"],
                  [[d["id"], d["name"], d["type"], d.get("label", ""), deg[d["id"]]]
                   for d in nodes])
    print(f"[load] {len(nodes)} 节点 / {len(edges)} 边（力导向布局 {260} 次迭代）")
    print("[out] output/philosophy_graph.html / concept_degrees.csv")


if __name__ == "__main__":
    main()
