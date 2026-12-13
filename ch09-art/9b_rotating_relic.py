#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 9-B：数字文物三维展示（零依赖）。

对应教材 9.3 文化遗产的保护与传承。
不调用 Blender：用参数化旋转体生成 .obj 网格，并输出 12 帧 SVG 转台图 + HTML 播放器。
模型是教学用的程序化陶罐，不是任何真实文物的扫描数据。

用法：python 9b_rotating_relic.py
产出：output/relic_mesh.obj、output/relic_frames/frame_01..12.svg、
      output/relic_turntable.html
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402

# 旋转体母线：(高度, 半径)，自下而上
PROFILE = [(0.00, 0.22), (0.08, 0.30), (0.18, 0.38), (0.30, 0.42),
           (0.45, 0.40), (0.60, 0.32), (0.72, 0.22), (0.80, 0.24),
           (0.86, 0.28), (0.90, 0.27)]
SEGMENTS = 24
FRAMES = 12


def write_obj(path: Path) -> tuple[int, int]:
    verts = []
    for y, rad in PROFILE:
        for s in range(SEGMENTS):
            a = 2 * math.pi * s / SEGMENTS
            verts.append((rad * math.cos(a), y, rad * math.sin(a)))
    lines = ["# 程序化陶罐网格，教学用；非真实文物扫描数据",
             "# 由 9b_rotating_relic.py 生成"]
    for x, y, z in verts:
        lines.append(f"v {x:.5f} {y:.5f} {z:.5f}")
    faces = []
    for i in range(len(PROFILE) - 1):
        for s in range(SEGMENTS):
            a = i * SEGMENTS + s + 1
            b = i * SEGMENTS + (s + 1) % SEGMENTS + 1
            c = (i + 1) * SEGMENTS + (s + 1) % SEGMENTS + 1
            d = (i + 1) * SEGMENTS + s + 1
            faces.append((a, b, c, d))
    for f in faces:
        lines.append("f " + " ".join(str(v) for v in f))
    viz.write_text(path, "\n".join(lines) + "\n")
    return len(verts), len(faces)


def frame_svg(angle: float, idx: int) -> str:
    w, h, cx, base = 360, 420, 180, 340
    scale = 300
    left = [(cx - rad * scale, base - y * scale) for y, rad in PROFILE]
    right = [(cx + rad * scale, base - y * scale) for y, rad in reversed(PROFILE)]
    outline = left + right
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in outline)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" font-family="Microsoft YaHei, sans-serif">',
        '<rect width="100%" height="100%" fill="#faf7f2"/>',
        f'<text x="{w/2:.0f}" y="30" text-anchor="middle" font-size="16" '
        'font-weight="bold" fill="#5b4636">程序化陶罐 · 转台视角</text>',
        f'<ellipse cx="{cx}" cy="{base+6}" rx="140" ry="16" fill="#e6ded2"/>',
        f'<polygon points="{d}" fill="#c99a6a" stroke="#7a5a3c" stroke-width="2"/>',
    ]
    # 表面纹饰：由旋转角决定的弧线，产生转动感
    for k in range(6):
        phase = (angle + k * 60) % 360
        t = phase / 360
        x = cx + (t - 0.5) * 150
        parts.append(f'<path d="M {x:.1f} {base-15:.1f} Q {x+18:.1f} {base-140:.1f} '
                     f'{x:.1f} {base-255:.1f}" fill="none" stroke="#8a4b2a" '
                     f'stroke-width="2" opacity="0.7"/>')
    top_y = base - PROFILE[-1][0] * scale
    top_r = PROFILE[-1][1] * scale
    parts.append(f'<ellipse cx="{cx}" cy="{top_y:.1f}" rx="{top_r:.1f}" ry="9" '
                 'fill="#a8784c" stroke="#7a5a3c" stroke-width="2"/>')
    parts.append(f'<text x="{w/2:.0f}" y="{h-22}" text-anchor="middle" font-size="12" '
                 f'fill="#7a6a5a">第 {idx:02d}/{FRAMES} 帧 · 旋转 {angle:.0f}°</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def html_player() -> str:
    frames = [f"relic_frames/frame_{i:02d}.svg" for i in range(1, FRAMES + 1)]
    arr = ", ".join(f'"{f}"' for f in frames)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>数字文物转台 · 第 9 章</title>
<style>
  body {{ font-family: "Microsoft YaHei", sans-serif; background: #f5f1ea; color: #4a3b2c;
         margin: 0; padding: 24px; text-align: center; }}
  h1 {{ font-size: 20px; }}
  #stage {{ background: #fff; display: inline-block; border-radius: 12px;
            box-shadow: 0 4px 18px rgba(0,0,0,.08); }}
  img {{ width: 360px; height: 420px; display: block; }}
  .bar {{ margin: 16px auto; max-width: 420px; display: flex; gap: 10px; align-items: center; }}
  button {{ padding: 6px 14px; cursor: pointer; }}
  input[type=range] {{ flex: 1; }}
  p.note {{ font-size: 13px; color: #7a6a5a; max-width: 640px; margin: 12px auto; }}
</style>
</head>
<body>
<h1>数字文物转台（程序化陶罐 · 教学模型）</h1>
<div id="stage"><img id="viewer" src="{frames[0]}" alt="旋转中的陶罐"></div>
<div class="bar">
  <button id="prev">上一帧</button>
  <button id="toggle">暂停</button>
  <button id="next">下一帧</button>
  <input id="seek" type="range" min="0" max="{FRAMES-1}" value="0">
</div>
<p class="note">本展示由纯 HTML + SVG 实现，无外部依赖。真实项目可用 Meshroom 重建模型后导入 Blender 渲染，或用 Three.js 加载 .gltf 实现自由视角。</p>
<script>
const frames = [{arr}];
let i = 0, playing = true;
const img = document.getElementById('viewer');
const seek = document.getElementById('seek');
function show(n) {{ i = (n + frames.length) % frames.length; img.src = frames[i]; seek.value = i; }}
document.getElementById('prev').onclick = () => show(i - 1);
document.getElementById('next').onclick = () => show(i + 1);
document.getElementById('toggle').onclick = e => {{ playing = !playing; e.target.textContent = playing ? '暂停' : '播放'; }};
seek.oninput = e => show(parseInt(e.target.value));
setInterval(() => {{ if (playing) show(i + 1); }}, 700);
</script>
</body>
</html>
"""


def main() -> None:
    out = viz.ensure_dir("output")
    frames = viz.ensure_dir(out / "relic_frames")
    nv, nf = write_obj(out / "relic_mesh.obj")
    for i in range(FRAMES):
        angle = i * 360 / FRAMES
        viz.write_text(frames / f"frame_{i+1:02d}.svg", frame_svg(angle, i + 1))
    viz.write_text(out / "relic_turntable.html", html_player())
    print(f"[mesh] {nv} 顶点 / {nf} 面 -> {out / 'relic_mesh.obj'}")
    print(f"[frames] {FRAMES} 帧 -> {frames}")
    print(f"[player] -> {out / 'relic_turntable.html'}（浏览器打开即可播放）")


if __name__ == "__main__":
    main()
