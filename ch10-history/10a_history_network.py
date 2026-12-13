#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 10-A：历史人物关系网络（networkx + PageRank）。

对应教材 10.1 数字史学概述、10.2 历史人物分析。
数据为教学用设定关系，人物取自宋代词人，边为演示设定，非史料考据。

用法：python 10a_history_network.py
产出：output/pagerank_top10.csv、output/relation_network.svg
"""
from __future__ import annotations

import sys
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402


def pagerank(graph: nx.Graph, alpha: float = 0.85, iters: int = 100,
             tol: float = 1e-9) -> dict[str, float]:
    """纯 Python 加权 PageRank，避开 networkx 对 scipy 的依赖。"""
    nodes = list(graph.nodes())
    n = len(nodes)
    score = {v: 1 / n for v in nodes}
    wdeg = {v: sum(graph[v][u].get("weight", 1) for u in graph.neighbors(v)) for v in nodes}
    for _ in range(iters):
        nxt = {v: (1 - alpha) / n for v in nodes}
        for u in nodes:
            if wdeg[u] == 0:
                continue
            for v in graph.neighbors(u):
                nxt[v] += alpha * score[u] * graph[u][v].get("weight", 1) / wdeg[u]
        delta = sum(abs(nxt[v] - score[v]) for v in nodes)
        score = nxt
        if delta < tol:
            break
    return score


def main() -> None:
    rows = viz.read_csv("data/relations.csv")
    g = nx.Graph()
    for r in rows:
        g.add_edge(r["source"], r["target"],
                   weight=int(r["weight"]), relation=r["relation"])

    pr = pagerank(g)
    deg = dict(g.degree(weight="weight"))
    top = sorted(pr.items(), key=lambda kv: -kv[1])[:10]
    viz.write_csv("output/pagerank_top10.csv", ["人物", "PageRank", "加权度数", "度中心性"],
                  [[name, round(score, 5), deg[name], round(nx.degree_centrality(g)[name], 4)]
                   for name, score in top])

    pos = nx.spring_layout(g, seed=42)
    nodes = {}
    for name, (x, y) in pos.items():
        rank = sorted(pr, key=lambda k: -pr[k]).index(name)
        nodes[name] = (0.04 + 0.92 * (x + 1) / 2, 0.04 + 0.92 * (y + 1) / 2,
                       6 + 16 * pr[name] / max(pr.values()),
                       "#c0392b" if rank < 5 else "#2980b9")
    edges = [(a, b, d["weight"] / 5) for a, b, d in g.edges(data=True)]
    viz.svg_network("output/relation_network.svg", "宋代词人关系网络（教学用设定数据）",
                    nodes, edges)
    print(f"[graph] {g.number_of_nodes()} 节点 / {g.number_of_edges()} 边")
    print("[pagerank] Top-10:")
    for name, score in top:
        print(f"  {name}: {score:.5f} (加权度 {deg[name]})")
    print("[out] output/pagerank_top10.csv / relation_network.svg")


if __name__ == "__main__":
    main()
