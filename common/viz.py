#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""零第三方依赖的图表与文件工具。

只用 Python 标准库，输出 SVG（矢量图，浏览器可直接打开、中文正常）和
PNG（手写 PNG 编码，用于像素图/热力图）。供各章练习脚本共用。

用法：
    import viz
    viz.write_csv("output/a.csv", ["x", "y"], [(1, 2), (3, 4)])
    viz.svg_line("output/a.svg", "标题", {"系列A": ([1, 2], [3, 4])})
    viz.svg_bar("output/b.svg", "标题", ["甲", "乙"], [3, 5])
    viz.svg_scatter("output/c.svg", "标题", [(1, 2, "A", "#e74c3c")])
    viz.png_heatmap("output/d.png", [[0, 1], [1, 0]])
"""
from __future__ import annotations

import csv
import html
import math
import struct
import zlib
from pathlib import Path

# ---------- 通用文件工具 ----------

def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def write_csv(path: str | Path, header: list[str], rows: list[list]) -> Path:
    """写 UTF-8 BOM 的 CSV，Excel 直接打开不乱码。"""
    p = Path(path)
    ensure_dir(p.parent)
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return p


def read_csv(path: str | Path) -> list[dict]:
    """读 UTF-8 BOM/UTF-8 CSV，返回 dict 列表。"""
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_text(path: str | Path, text: str) -> Path:
    p = Path(path)
    ensure_dir(p.parent)
    p.write_text(text, encoding="utf-8")
    return p


# ---------- SVG 图表 ----------

_PALETTE = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad", "#d35400",
            "#16a085", "#2c3e50", "#7f8c8d", "#f39c12", "#1abc9c"]


def _svg_header(w: int, h: int, title: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" font-family="Microsoft YaHei, SimHei, sans-serif">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{w/2:.0f}" y="28" text-anchor="middle" font-size="16" '
        f'font-weight="bold" fill="#2c3e50">{html.escape(title)}</text>',
    ]


def _svg_axes(parts: list[str], x0: float, y0: float, x1: float, y1: float,
              ymax: float, xlabel: str, ylabel: str, ticks: int = 5) -> None:
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="#555" stroke-width="1.2"/>')
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#555" stroke-width="1.2"/>')
    for i in range(ticks + 1):
        y = y0 - (y0 - y1) * i / ticks
        v = ymax * i / ticks
        parts.append(f'<line x1="{x0-4}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="#eee"/>')
        parts.append(f'<text x="{x0-8}" y="{y+4:.1f}" text-anchor="end" font-size="10" fill="#666">{v:.2f}</text>')
    parts.append(f'<text x="{(x0+x1)/2:.0f}" y="{y0+34:.0f}" text-anchor="middle" font-size="12" fill="#666">{html.escape(xlabel)}</text>')
    parts.append(f'<text x="14" y="{(y0+y1)/2:.0f}" font-size="12" fill="#666" transform="rotate(-90 14 {(y0+y1)/2:.0f})">{html.escape(ylabel)}</text>')


def svg_line(path: str | Path, title: str, series: dict[str, tuple[list, list]],
             xlabel: str = "", ylabel: str = "", width: int = 720, height: int = 400) -> Path:
    """折线图。series = {名称: (x列表, y列表)}。"""
    parts = _svg_header(width, height, title)
    x0, y0, x1, y1 = 70.0, height - 60.0, width - 30.0, 60.0
    all_y = [v for _, ys in series.values() for v in ys]
    ymax = max(all_y) * 1.15 if all_y and max(all_y) > 0 else 1.0
    all_x = [v for xs, _ in series.values() for v in xs]
    xmin, xmax = (min(all_x), max(all_x)) if all_x else (0, 1)
    if xmin == xmax:
        xmax = xmin + 1

    _svg_axes(parts, x0, y0, x1, y1, ymax, xlabel, ylabel)
    for si, (name, (xs, ys)) in enumerate(series.items()):
        color = _PALETTE[si % len(_PALETTE)]
        pts = []
        for x, y in zip(xs, ys):
            px = x0 + (x - xmin) / (xmax - xmin) * (x1 - x0)
            py = y0 - y / ymax * (y0 - y1)
            pts.append((px, py))
        if pts:
            d = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
            parts.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="2"/>')
            for px, py in pts:
                parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="{color}"/>')
        lx = x1 - 150 + (si % 2) * 155
        ly = 42 + (si // 2) * 18
        parts.append(f'<rect x="{lx-4}" y="{ly-10}" width="12" height="12" fill="{color}"/>')
        parts.append(f'<text x="{lx+12}" y="{ly}" font-size="11" fill="#444">{html.escape(name)}</text>')
    parts.append("</svg>")
    return write_text(path, "\n".join(parts))


def svg_bar(path: str | Path, title: str, labels: list, values: list,
            xlabel: str = "", ylabel: str = "", width: int = 800, height: int = 400) -> Path:
    parts = _svg_header(width, height, title)
    x0, y0, x1, y1 = 70.0, height - 70.0, width - 30.0, 60.0
    ymax = max(values) * 1.15 if values and max(values) > 0 else 1.0
    _svg_axes(parts, x0, y0, x1, y1, ymax, xlabel, ylabel)
    n = max(len(labels), 1)
    slot = (x1 - x0) / n
    bw = slot * 0.68
    for i, (lab, v) in enumerate(zip(labels, values)):
        bx = x0 + i * slot + (slot - bw) / 2
        bh = v / ymax * (y0 - y1)
        color = _PALETTE[i % len(_PALETTE)]
        parts.append(f'<rect x="{bx:.1f}" y="{y0-bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{color}"/>')
        parts.append(f'<text x="{bx+bw/2:.1f}" y="{y0-bh-4:.1f}" text-anchor="middle" font-size="10" fill="#333">{v}</text>')
        parts.append(f'<text x="{bx+bw/2:.1f}" y="{y0+16:.1f}" text-anchor="middle" font-size="10" fill="#555" '
                     f'transform="rotate(30 {bx+bw/2:.1f} {y0+16:.1f})">{html.escape(str(lab))}</text>')
    parts.append("</svg>")
    return write_text(path, "\n".join(parts))


def svg_scatter(path: str | Path, title: str, points: list[tuple],
                xlabel: str = "", ylabel: str = "", width: int = 720,
                height: int = 480) -> Path:
    """points = [(x, y, label, color), ...]。"""
    parts = _svg_header(width, height, title)
    x0, y0, x1, y1 = 70.0, height - 60.0, width - 30.0, 60.0
    xs = [p[0] for p in points] or [0, 1]
    ys = [p[1] for p in points] or [0, 1]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if xmin == xmax:
        xmax = xmin + 1
    if ymin == ymax:
        ymax = ymin + 1
    ytop = ymax * 1.1 if ymax > 0 else 1
    _svg_axes(parts, x0, y0, x1, y1, ytop, xlabel, ylabel)
    for x, y, label, color in points:
        px = x0 + (x - xmin) / (xmax - xmin) * (x1 - x0)
        py = y0 - (y - ymin) / (ymax - ymin) * (y0 - y1)
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{color}" opacity="0.85"/>')
        parts.append(f'<text x="{px+7:.1f}" y="{py-5:.1f}" font-size="9" fill="#333">{html.escape(str(label))}</text>')
    parts.append("</svg>")
    return write_text(path, "\n".join(parts))


def svg_network(path: str | Path, title: str, nodes: dict[str, tuple[float, float, int, str]],
                edges: list[tuple[str, str, float]], width: int = 760, height: int = 560) -> Path:
    """nodes = {name: (x, y, size, color)}，坐标已归一化 [0,1]；edges = [(a,b,weight)]。"""
    parts = _svg_header(width, height, title)
    x0, y0, x1, y1 = 30.0, 50.0, width - 30.0, height - 30.0
    for a, b, w in edges:
        if a not in nodes or b not in nodes:
            continue
        ax, ay, _, _ = nodes[a]
        bx, by, _, _ = nodes[b]
        parts.append(f'<line x1="{x0+ax*(x1-x0):.1f}" y1="{y0+ay*(y1-y0):.1f}" '
                     f'x2="{x0+bx*(x1-x0):.1f}" y2="{y0+by*(y1-y0):.1f}" '
                     f'stroke="#b0b0b0" stroke-width="{max(0.4, min(3.0, w)):.1f}" opacity="0.7"/>')
    for name, (nx, ny, size, color) in nodes.items():
        cx, cy = x0 + nx * (x1 - x0), y0 + ny * (y1 - y0)
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size:.1f}" fill="{color}" opacity="0.9"/>')
        parts.append(f'<text x="{cx:.1f}" y="{cy-size-5:.1f}" text-anchor="middle" font-size="9" fill="#333">{html.escape(name)}</text>')
    parts.append("</svg>")
    return write_text(path, "\n".join(parts))


# ---------- 手写 PNG 编码 ----------

def _chunk(tag: bytes, data: bytes) -> bytes:
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def save_png(path: str | Path, rows: list[list[tuple[int, int, int]]]) -> Path:
    """rows: 二维像素，每像素 (R,G,B)，0-255。纯标准库写 PNG。"""
    h = len(rows)
    w = len(rows[0]) if h else 0
    raw = bytearray()
    for row in rows:
        raw.append(0)  # filter type 0
        for r, g, b in row:
            raw.extend((r & 255, g & 255, b & 255))
    png = (b"\x89PNG\r\n\x1a\n" +
           _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
           _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           _chunk(b"IEND", b""))
    p = Path(path)
    ensure_dir(p.parent)
    p.write_bytes(png)
    return p


def png_heatmap(path: str | Path, matrix: list[list[float]], cell: int = 24) -> Path:
    """把数值矩阵画成热力图 PNG（蓝→红），无文字，配合 SVG 标注使用。"""
    vals = [v for row in matrix for v in row] or [0]
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1
    rows = []
    for row in matrix:
        pixrow = []
        for v in row:
            t = (v - lo) / span
            r = int(255 * t)
            b = int(255 * (1 - t))
            g = int(60 * (1 - abs(2 * t - 1)))
            pixrow.extend([(r, g, b)] * cell)
        for _ in range(cell):
            rows.append(pixrow)
    return save_png(path, rows)


def kmeans(points: list[list[float]], k: int = 3, seed: int = 42,
           iters: int = 30) -> tuple[list[int], list[list[float]]]:
    """纯 Python KMeans（欧氏距离），返回 (标签, 质心)。用于无 sklearn 环境。"""
    import random
    rng = random.Random(seed)
    centers = [points[rng.randrange(len(points))][:] for _ in range(k)]
    labels = [0] * len(points)
    for _ in range(iters):
        changed = False
        for i, p in enumerate(points):
            d = [sum((a - b) ** 2 for a, b in zip(p, c)) for c in centers]
            lab = min(range(k), key=lambda j: d[j])
            if lab != labels[i]:
                labels[i] = lab
                changed = True
        if not changed:
            break
        for j in range(k):
            members = [p for p, l in zip(points, labels) if l == j]
            if members:
                centers[j] = [sum(m[d] for m in members) / len(members)
                              for d in range(len(members[0]))]
    return labels, centers
