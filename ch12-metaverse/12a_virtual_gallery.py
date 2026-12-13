#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 12-A：虚拟展厅（纯 HTML + SVG，零依赖）。

对应教材 12.2 虚拟社区。不用 Three.js CDN：用 SVG 场景 + 原生 JS 实现
展品点击说明、左右切换视角、键盘导航。可离线打开。

用法：python 12a_virtual_gallery.py
产出：output/virtual_gallery.html
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402


def build_html(exhibits: list[dict], title: str = "虚拟展厅 · 数字人文课程作品") -> str:
    cards = []
    for i, e in enumerate(exhibits):
        x = 70 + i * 150
        cards.append(f"""
<g class="exhibit" data-id="{e['id']}" transform="translate({x},250)" style="cursor:pointer">
  <rect x="-52" y="-72" width="104" height="144" rx="6" fill="#ffffff" stroke="{e['color']}" stroke-width="3"/>
  <circle cx="0" cy="-28" r="26" fill="{e['color']}" opacity="0.75"/>
  <rect x="-34" y="14" width="68" height="8" rx="4" fill="{e['color']}"/>
  <rect x="-24" y="30" width="48" height="6" rx="3" fill="#d0d0d0"/>
  <text x="0" y="118" text-anchor="middle" font-size="12" fill="#444">{html.escape(e['title'])}</text>
</g>""")
    data_js = json.dumps(exhibits, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
  body {{ margin:0; font-family:"Microsoft YaHei",sans-serif; background:#20242b; color:#eee; text-align:center; }}
  h1 {{ font-size:20px; padding:18px 0 6px; margin:0; }}
  p.tip {{ font-size:13px; color:#9aa4b2; margin:0 0 12px; }}
  #scene {{ width:900px; max-width:96vw; margin:0 auto; background:#2c313a; border-radius:12px; overflow:hidden; }}
  #panel {{ max-width:760px; margin:16px auto 40px; padding:16px 20px; background:#2c313a;
            border-radius:10px; text-align:left; min-height:90px; }}
  #panel h2 {{ font-size:17px; margin:0 0 8px; color:#e6c07b; }}
  #panel p {{ font-size:14px; line-height:1.7; color:#c8ced8; margin:0; }}
  button {{ background:#3c4450; color:#eee; border:1px solid #5a6472; border-radius:6px;
            padding:6px 14px; cursor:pointer; margin:0 4px; }}
  button:hover {{ background:#4a5563; }}
</style>
</head>
<body>
<h1>{html.escape(title)}</h1>
<p class="tip">点击展品查看说明；用左右方向键切换视角。本页为离线 SVG 版本，不依赖 Three.js。</p>
<div id="scene">
<svg id="svg" viewBox="0 0 900 480" width="100%" xmlns="http://www.w3.org/2000/svg">
  <rect width="900" height="480" fill="#2c313a"/>
  <g id="world">
    <polygon points="0,120 900,120 900,480 0,480" fill="#3a414c"/>
    <polygon points="0,120 900,120 780,60 120,60" fill="#454d59"/>
    <rect x="0" y="118" width="900" height="4" fill="#5a6472"/>
    <line x1="0" y1="360" x2="900" y2="360" stroke="#222831" stroke-width="3"/>
    {''.join(cards)}
  </g>
</svg>
</div>
<p style="margin-top:12px">
  <button id="left">← 上一视角</button>
  <button id="right">下一视角 →</button>
</p>
<div id="panel"><h2>请点击一件展品</h2><p>展品说明会显示在这里。</p></div>
<script>
const exhibits = {data_js};
const world = document.getElementById('world');
const panel = document.getElementById('panel');
let view = 0;
const views = [0, -60, -120];
function render() {{
  world.setAttribute('transform', 'translate(' + views[view] + ',0)');
}}
document.querySelectorAll('.exhibit').forEach(el => {{
  el.addEventListener('click', () => {{
    const e = exhibits.find(x => x.id === el.dataset.id);
    panel.innerHTML = '<h2>' + e.title + ' · ' + e.era + '</h2><p>' + e.desc + '</p>';
    document.querySelectorAll('.exhibit rect').forEach(r => r.setAttribute('stroke-width','3'));
    el.querySelector('rect').setAttribute('stroke-width','6');
  }});
}});
document.getElementById('left').onclick = () => {{ view = (view + views.length - 1) % views.length; render(); }};
document.getElementById('right').onclick = () => {{ view = (view + 1) % views.length; render(); }};
document.addEventListener('keydown', e => {{
  if (e.key === 'ArrowLeft') document.getElementById('left').click();
  if (e.key === 'ArrowRight') document.getElementById('right').click();
}});
</script>
</body>
</html>
"""


def main() -> None:
    exhibits = json.loads(Path("data/exhibits.json").read_text(encoding="utf-8"))
    out = viz.ensure_dir("output") / "virtual_gallery.html"
    viz.write_text(out, build_html(exhibits))
    print(f"[gallery] {len(exhibits)} 件展品 -> {out}")
    print("[view] 用浏览器打开，点击展品查看说明，方向键切换视角")


if __name__ == "__main__":
    main()
