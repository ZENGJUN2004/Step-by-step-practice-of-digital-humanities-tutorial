#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 7-B：音乐合作网络（离线轻量版）。

原版依赖 networkx + matplotlib。本版用标准库建图、纯 Python 迭代 PageRank，
用 common/viz.py 输出 SVG 网络图，零第三方依赖。

用法：python 7b_music_network_lite.py
"""
from __future__ import annotations

import csv
import random
import sys
from collections import Counter, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz

ALPHA = 0.85
COLORS = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad", "#d35400"]


def load_graph(path: Path) -> dict[str, dict[str, float]]:
    g: dict[str, dict[str, float]] = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            a, b = r["source"].strip(), r["target"].strip()
            w = float(r.get("weight", 1) or 1)
            g.setdefault(a, {}).setdefault(b, 0.0)
            g.setdefault(b, {}).setdefault(a, 0.0)
            g[a][b] += w
            g[b][a] += w
    return g


def pagerank(g: dict[str, dict[str, float]], iters: int = 100) -> dict[str, float]:
    nodes = list(g)
    n = len(nodes)
    wdeg = {u: sum(g[u].values()) for u in nodes}
    pr = {u: 1.0 / n for u in nodes}
    for _ in range(iters):
        nxt = {u: (1 - ALPHA) / n for u in nodes}
        for u in nodes:
            for v, w in g[u].items():
                nxt[v] += ALPHA * pr[u] * w / wdeg[u]
        delta = sum(abs(nxt[u] - pr[u]) for u in nodes)
        pr = nxt
        if delta < 1e-12:
            break
    return pr


def closeness(g: dict[str, dict[str, float]], u: str) -> float:
    """按无权重跳数算接近中心性（连通分量内）。"""
    dist = {u: 0}
    q = deque([u])
    while q:
        x = q.popleft()
        for y in g[x]:
            if y not in dist:
                dist[y] = dist[x] + 1
                q.append(y)
    if len(dist) <= 1:
        return 0.0
    return (len(dist) - 1) / sum(dist.values())


def layout(g: dict[str, dict[str, float]]) -> dict[str, tuple[float, float]]:
    """固定种子的圆形布局，避免依赖 spring_layout。"""
    rng = random.Random(42)
    nodes = sorted(g)
    r = 0.42
    return {n: (0.5 + r * __import__("math").cos(2 * __import__("math").pi * i / len(nodes)) + rng.uniform(-0.02, 0.02),
                0.5 + r * __import__("math").sin(2 * __import__("math").pi * i / len(nodes)) + rng.uniform(-0.02, 0.02))
            for i, n in enumerate(nodes)}


def main() -> None:
    g = load_graph(Path("data/collaborations.csv"))
    pr = pagerank(g)
    ranked = sorted(pr.items(), key=lambda kv: -kv[1])
    top5 = ranked[:5]
    top_set = {n for n, _ in top5}
    print(f"[load] {len(g)} 位作曲家 / {sum(len(v) for v in g.values())//2} 条合作边")
    print("[PageRank Top-5]")
    for i, (n, s) in enumerate(top5, 1):
        print(f"  {i}. {n:16s} {s:.4f}  加权度={sum(g[n].values()):.0f}  "
              f"接近中心性={closeness(g, n):.4f}")

    out = Path("output")
    viz.ensure_dir(out)
    viz.write_csv(out / "pagerank_top_lite.csv", ["rank", "composer", "pagerank", "weighted_degree"],
                  [[i, n, f"{s:.4f}", sum(g[n].values())] for i, (n, s) in enumerate(top5, 1)])
    viz.write_csv(out / "node_metrics.csv", ["composer", "pagerank", "weighted_degree", "closeness", "is_top5"],
                  [[n, f"{pr[n]:.4f}", sum(g[n].values()), f"{closeness(g,n):.4f}", n in top_set]
                   for n in sorted(g)])

    pos = layout(g)
    max_w = max(w for v in g.values() for w in v.values())
    edges = [(a, b, w / max_w) for a, nbrs in g.items() for b, w in nbrs.items() if a < b]
    nodes = {}
    for n in g:
        size = 6 + min(14, sum(g[n].values()) / 4)
        nodes[n] = (*pos[n], size, COLORS[0] if n in top_set else COLORS[1])
    viz.svg_network(out / "music_network.svg", "音乐合作网络（红色 = PageRank Top-5）", nodes, edges)
    print("[out] output/music_network.svg / pagerank_top_lite.csv / node_metrics.csv")


if __name__ == "__main__":
    main()
