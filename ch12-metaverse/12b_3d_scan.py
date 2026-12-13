#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 12-B：数字文物扫描流程演示（零依赖）。

对应教材 12.1 数字孪生。模拟 36 张多角度照片中的 12 张缩略图，
输出接触表与一个简化的陶片网格。不是照片三维重建的替代品。

用法：python 12b_3d_scan.py
产出：output/scan_photos/*.svg、output/scan_contact_sheet.svg、
      output/fragment_mesh.obj
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402

ANGLES = list(range(0, 360, 30))  # 12 个视角，实际采集建议 36 张（间隔 10°）
SEGMENTS = 16


def photo_svg(angle: int) -> str:
    cx, cy = 150, 150
    # 陶片轮廓随视角改变宽高比，模拟转动中的同一物体
    w = 60 + 22 * math.cos(math.radians(angle))
    h = 82 - 10 * abs(math.sin(math.radians(angle)))
    pts = [(cx - w, cy + h // 2), (cx - w // 2, cy - h // 2),
           (cx + w // 2, cy - h + 12), (cx + w, cy - h // 4),
           (cx + w // 3, cy + h // 2)]
    d = " ".join(f"{x},{y}" for x, y in pts)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="0 0 300 300">
<rect width="300" height="300" fill="#e8e4dc"/>
<text x="150" y="24" text-anchor="middle" font-size="13" fill="#5a5048">视角 {angle:03d}°</text>
<ellipse cx="150" cy="238" rx="96" ry="12" fill="#d2ccc0"/>
<polygon points="{d}" fill="#b98a63" stroke="#7a5a3c" stroke-width="2"/>
<path d="M {cx-w//2} {cy+6} Q {cx} {cy-h//3} {cx+w//2} {cy-8}" fill="none" stroke="#8a5a38" stroke-width="2"/>
<text x="150" y="282" text-anchor="middle" font-size="11" fill="#7a7068">模拟采集帧 · 非真实照片</text>
</svg>"""


def contact_sheet(count: int) -> str:
    cols, cw, ch = 4, 300, 300
    rows = math.ceil(count / cols)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols*cw}" height="{rows*ch+40}" '
             'viewBox="0 0 %d %d" font-family="Microsoft YaHei, sans-serif">' % (cols*cw, rows*ch+40),
             '<rect width="100%" height="100%" fill="#fff"/>',
             f'<text x="{cols*cw/2:.0f}" y="26" text-anchor="middle" font-size="16" '
             'font-weight="bold" fill="#333">多角度采集接触表（12/36 帧示意）</text>']
    for i in range(count):
        x, y = (i % cols) * cw, 40 + (i // cols) * ch
        parts.append(f'<svg x="{x}" y="{y}" width="{cw}" height="{ch}" '
                     f'viewBox="0 0 {cw} {ch}" class="frame">')
        parts.append(f'<image href="scan_photos/photo_{i+1:02d}.svg" width="{cw}" height="{ch}"/>')
        parts.append("</svg>")
    parts.append("</svg>")
    return "\n".join(parts)


def fragment_obj() -> tuple[int, int]:
    # 用极坐标生成一个不规则陶片近似面，绕轴旋转 16 段
    verts = []
    rings = [(0.0, 0.10), (0.25, 0.34), (0.5, 0.46), (0.75, 0.36), (1.0, 0.08)]
    for y, rad in rings:
        for s in range(SEGMENTS):
            a = 2 * math.pi * s / SEGMENTS
            r = rad * (0.9 + 0.1 * math.sin(3 * a + y * 4))
            verts.append((r * math.cos(a), y, r * math.sin(a)))
    lines = ["# 教学用陶片近似网格；非照片重建结果"]
    for x, y, z in verts:
        lines.append(f"v {x:.5f} {y:.5f} {z:.5f}")
    faces = []
    for i in range(len(rings) - 1):
        for s in range(SEGMENTS):
            a = i * SEGMENTS + s + 1
            b = i * SEGMENTS + (s + 1) % SEGMENTS + 1
            c = (i + 1) * SEGMENTS + (s + 1) % SEGMENTS + 1
            d = (i + 1) * SEGMENTS + s + 1
            faces.append((a, b, c, d))
    for f in faces:
        lines.append("f " + " ".join(str(v) for v in f))
    viz.write_text("output/fragment_mesh.obj", "\n".join(lines) + "\n")
    return len(verts), len(faces)


def main() -> None:
    out = viz.ensure_dir("output")
    photos = viz.ensure_dir(out / "scan_photos")
    for i, angle in enumerate(ANGLES, 1):
        viz.write_text(photos / f"photo_{i:02d}.svg", photo_svg(angle))
    viz.write_text(out / "scan_contact_sheet.svg", contact_sheet(len(ANGLES)))
    nv, nf = fragment_obj()
    print(f"[photos] {len(ANGLES)} 个视角 -> {photos}")
    print(f"[contact] -> {out / 'scan_contact_sheet.svg'}")
    print(f"[mesh] {nv} 顶点 / {nf} 面 -> {out / 'fragment_mesh.obj'}（程序化，非重建）")


if __name__ == "__main__":
    main()
