#!/usr/bin/env python3
"""
Exercise 7-B: 音乐合作网络（networkx + PageRank）
对应教材 7.3 音乐网络分析、7.4 合作图谱

读入 20 位作曲家的合作关系（CSV），用 networkx 建模，
计算 PageRank，找出 Top-5 关键节点（"枢纽作曲家"）。

用法:
    pip install networkx matplotlib
    python 7b_music_network.py
    # 结果在 output/（网络图 + PageRank 表）
"""
import argparse
import csv
from pathlib import Path

import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def load_collaborations(path: Path) -> nx.Graph:
    """从 CSV（source, target, weight）构建无向合作图。"""
    G = nx.Graph()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    for r in rows:
        s, t = r["source"].strip(), r["target"].strip()
        w = float(r.get("weight", 1) or 1)
        G.add_edge(s, t, weight=w)
    print(f"[load] {len(G)} 位作曲家，{len(G.edges)} 条合作边")
    return G


def page_rank_top(G: nx.Graph, top_n: int = 5) -> list:
    pr = nx.pagerank(G, weight="weight", alpha=0.85)
    ranked = sorted(pr.items(), key=lambda kv: kv[1], reverse=True)
    return ranked[:top_n]


def draw_network(G: nx.Graph, out_path: Path, top_set: set) -> None:
    """画合作网络：节点大小按度数，高亮 Top PageRank 节点。"""
    pos = nx.spring_layout(G, seed=42)
    degrees = dict(G.degree())

    fig, ax = plt.subplots(figsize=(12, 9))
    # 节点（普通）
    normal_nodes = [n for n in G.nodes if n not in top_set]
    normal_sizes = [250 + 80 * degrees[n] for n in normal_nodes]
    nx.draw_networkx_nodes(
        G, pos, nodelist=normal_nodes,
        node_size=normal_sizes,
        node_color="#3498db", alpha=0.85, ax=ax,
    )
    # 边
    edge_weights = [G[u][v]["weight"] for u, v in G.edges]
    edge_widths = [0.5 + 1.2 * (w / max(edge_weights)) for w in edge_weights]
    nx.draw_networkx_edges(
        G, pos, ax=ax,
        width=edge_widths, alpha=0.4, edge_color="#888",
    )
    # 高亮 Top 节点
    top_sizes = [400 + 120 * degrees[n] for n in top_set]
    nx.draw_networkx_nodes(
        G, pos, nodelist=list(top_set),
        node_size=top_sizes,
        node_color="#e74c3c", alpha=1.0, ax=ax,
    )
    # 标签
    labels = {n: n for n in G.nodes}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=9, ax=ax)
    # Top 标签加粗（再画一层）
    top_labels = {n: n for n in top_set}
    nx.draw_networkx_labels(G, pos, labels=top_labels, font_size=12,
                            font_weight="bold", ax=ax)

    ax.set_title("音乐家合作网络（红色 = PageRank Top-5 枢纽）", fontsize=14)
    ax.axis("off")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[plot] 网络图 -> {out_path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/collaborations.csv", type=Path)
    ap.add_argument("--output", default="output", type=Path)
    ap.add_argument("--top-n", type=int, default=5)
    args = ap.parse_args()

    if not args.data.exists():
        raise SystemExit(f"合作数据不存在：{args.data}")

    G = load_collaborations(args.data)

    # PageRank Top-5
    top = page_rank_top(G, args.top_n)
    top_set = {n for n, _ in top}

    print(f"\n[PageRank Top-{args.top_n}]")
    for i, (node, score) in enumerate(top, 1):
        deg = G.degree(node)
        print(f"  {i}. {node:12s} score={score:.4f}  degree={deg}")

    # 中心性对比
    closeness = nx.closeness_centrality(G)
    print("\n[对比] 各 Top 节点的中心性：")
    for node, _ in top:
        print(f"  {node:12s} betweenness={nx.betweenness_centrality(G, weight='weight')[node]:.4f} "
              f"closeness={closeness[node]:.4f}")

    # 画图
    out = args.output / "music_network.png"
    draw_network(G, out, top_set)

    # 输出 CSV
    out_csv = args.output / "pagerank_top.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "composer", "pagerank", "degree"])
        for i, (node, score) in enumerate(top, 1):
            w.writerow([i, node, f"{score:.4f}", G.degree(node)])
    print(f"\n[csv] {out_csv}")


if __name__ == "__main__":
    main()
