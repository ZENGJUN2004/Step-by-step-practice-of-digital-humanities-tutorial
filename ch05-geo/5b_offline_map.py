#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 5-B：空间文本可视化（离线交互版）。

原版 5b_leaflet_map.html 依赖 Leaflet CDN 与在线瓦片。本版读取
data/trajectories.json，生成内联 SVG + 原生 JS 的交互 HTML，无外部请求。

功能：按诗人筛选轨迹、点击节点查看事件、时间轴排序。
用法：python 5b_offline_map.py
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz

COLORS = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad", "#d35400"]
W, H = 900, 560
X0, X1, Y0, Y1 = 60.0, W - 30.0, 55.0, H - 60.0
LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = 70.0, 116.0, 27.0, 47.0


def px(lon: float) -> float:
    return X0 + (lon - LON_MIN) / (LON_MAX - LON_MIN) * (X1 - X0)


def py(lat: float) -> float:
    return Y1 - (lat - LAT_MIN) / (LAT_MAX - LAT_MIN) * (Y1 - Y0)


def main() -> None:
    data = json.loads(Path("data/trajectories.json").read_text(encoding="utf-8"))
    points = data["points"]
    routes = data["routes"]
    poets = list(dict.fromkeys(p["poet"] for p in points))
    pcolor = {p: COLORS[i % len(COLORS)] for i, p in enumerate(poets)}

    parts = [f'<svg id="map" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'width="100%" style="max-width:{W}px;background:#f8fbff;border:1px solid #dde">']
    parts.append(f'<text x="{W/2:.0f}" y="30" text-anchor="middle" font-size="16" '
                 f'font-weight="bold" fill="#2c3e50">{html.escape(data["title"])}</text>')
    for lon in range(70, 117, 10):
        parts.append(f'<line x1="{px(lon):.1f}" y1="{Y0}" x2="{px(lon):.1f}" y2="{Y1}" '
                     f'stroke="#dfe8f0" stroke-dasharray="4 4"/>')
        parts.append(f'<text x="{px(lon):.1f}" y="{Y1+18}" text-anchor="middle" '
                     f'font-size="10" fill="#95a5a6">{lon}°E</text>')
    for lat in range(30, 48, 5):
        parts.append(f'<line x1="{X0}" y1="{py(lat):.1f}" x2="{X1}" y2="{py(lat):.1f}" '
                     f'stroke="#dfe8f0" stroke-dasharray="4 4"/>')
        parts.append(f'<text x="{X0-8}" y="{py(lat)+4:.1f}" text-anchor="end" '
                     f'font-size="10" fill="#95a5a6">{lat}°N</text>')

    by_id = {p["id"]: p for p in points}
    for r in routes:
        a, b = by_id.get(r["from"]), by_id.get(r["to"])
        if not a or not b:
            continue
        parts.append(f'<line class="route" data-poet="{html.escape(r["poet"])}" '
                     f'x1="{px(a["lon"]):.1f}" y1="{py(a["lat"]):.1f}" '
                     f'x2="{px(b["lon"]):.1f}" y2="{py(b["lat"]):.1f}" '
                     f'stroke="{pcolor[r["poet"]]}" stroke-width="2" opacity="0.55"/>')

    for p in sorted(points, key=lambda x: x["year"]):
        cx, cy = px(p["lon"]), py(p["lat"])
        payload = html.escape(json.dumps(p, ensure_ascii=False))
        parts.append(f'<g class="node" data-poet="{html.escape(p["poet"])}" data-info=\'{payload}\' '
                     f'style="cursor:pointer">'
                     f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{pcolor[p["poet"]]}" '
                     f'stroke="#fff" stroke-width="2"/>'
                     f'<text x="{cx+12:.1f}" y="{cy-4:.1f}" font-size="11" fill="#2c3e50">'
                     f'{html.escape(p["city"])} · {p["year"]}</text></g>')
    parts.append("</svg>")

    buttons = "".join(
        f'<button onclick="filter(\'{html.escape(p)}\')">{html.escape(p)}</button>' for p in poets)
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>{html.escape(data['title'])}</title>
<style>
body{{font-family:"Microsoft YaHei",sans-serif;margin:2em auto;max-width:1000px;padding:0 1em;color:#2c3e50}}
button{{padding:6px 14px;margin:0 6px 12px 0;border:1px solid #bbb;background:#fff;border-radius:4px;cursor:pointer}}
button:hover{{background:#ecf5fb}}
#detail{{margin-top:1em;padding:1em;border-left:4px solid #2980b9;background:#f6f9fc;min-height:4em}}
small{{color:#7f8c8d}}
</style></head><body>
<h1>{html.escape(data['title'])}</h1>
<p><small>{html.escape(data['description'])} · 内联 SVG，无外部依赖</small></p>
<div>{buttons}<button onclick="filter('全部')">全部</button></div>
{''.join(parts)}
<div id="detail">点击任一节点查看城市、年份与事件。</div>
<script>
function filter(poet){{
  document.querySelectorAll('.node,.route').forEach(function(el){{
    el.style.display = (poet==='全部'||el.dataset.poet===poet)?'':'none';
  }});
}}
document.querySelectorAll('.node').forEach(function(g){{
  g.addEventListener('click', function(){{
    var p = JSON.parse(this.dataset.info);
    document.getElementById('detail').innerHTML =
      '<b>'+p.poet+'</b> · '+p.city+' · '+p.year+'<br>'+p.event+
      '<br><small>坐标 ('+p.lat+', '+p.lon+')</small>';
  }});
}});
</script></body></html>"""
    viz.write_text("output/trajectory_map.html", page)
    viz.write_csv("output/trajectory_points.csv",
                  ["id", "poet", "city", "lat", "lon", "year", "event"],
                  [[p["id"], p["poet"], p["city"], p["lat"], p["lon"],
                    p["year"], p["event"]] for p in points])
    print(f"[out] output/trajectory_map.html（{len(points)} 节点 / {len(routes)} 条轨迹）")


if __name__ == "__main__":
    main()
