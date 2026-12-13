#!/usr/bin/env python3
"""
Exercise 2-B: 红楼梦人物对话网络
对应教材 2.5 网络化
"""
import json
import math
import re
import sys
from pathlib import Path
from collections import Counter

import networkx as nx
try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402


CHARS = [
    "贾宝玉", "林黛玉", "薛宝钗", "史湘云", "贾母", "王熙凤",
    "刘姥姥", "贾政", "贾环", "贾琏", "迎春", "探春",
    "惜春", "元春", "妙玉", "袭人", "晴雯", "紫鹃",
]

# 示例对话对（实际使用时替换为公开语料）
DIALOGS = [
    ("贾宝玉", "林黛玉", 120),
    ("贾宝玉", "薛宝钗", 80),
    ("贾宝玉", "史湘云", 45),
    ("林黛玉", "薛宝钗", 60),
    ("林黛玉", "贾母", 70),
    ("贾母", "王熙凤", 90),
    ("王熙凤", "刘姥姥", 30),
    ("刘姥姥", "贾母", 15),
    ("贾政", "贾环", 40),
    ("贾琏", "王熙凤", 55),
    ("迎春", "贾母", 20),
    ("探春", "贾母", 25),
    ("惜春", "贾母", 15),
    ("元春", "贾宝玉", 30),
    ("妙玉", "林黛玉", 20),
    ("袭人", "贾宝玉", 65),
    ("晴雯", "贾宝玉", 35),
    ("紫鹃", "林黛玉", 28),
]


def build_graph() -> nx.Graph:
    G = nx.Graph()
    for c in CHARS:
        G.add_node(c, weight=0)
    for a, b, w in DIALOGS:
        G.add_edge(a, b, weight=w)
    return G


def save_report(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    G = build_graph()
    deg = dict(G.degree(weight="weight"))
    top10 = sorted(deg.items(), key=lambda x: -x[1])[:10]
    viz.write_csv(out_dir / "degree_top10.csv", ["char", "weighted_degree"],
                  [[c, d] for c, d in top10])

    if plt is not None:
        pos = nx.spring_layout(G, seed=42)
        node_sizes = [100 * d for _, d in G.degree()]
        node_colors = plt.cm.Paired([i / len(G) for i in range(len(G))])
        draw_kwargs = dict(
            node_color=node_colors, node_size=node_sizes,
            labels={n: n for n in G.nodes},
            with_labels=True, font_size=10)
        edge_widths = [d["weight"] / 10 for _, _, d in G.edges(data=True)]
        if nx.__version__.split(".")[0] >= "3":
            # networkx>=3.0 将 edge_width 改名为 width
            draw_kwargs["width"] = edge_widths
        else:
            draw_kwargs["edge_width"] = edge_widths
        plt.figure(figsize=(10, 8))
        nx.draw(G, pos, **draw_kwargs)
        plt.title("《红楼梦》人物对话网络（示例数据）")
        plt.axis("off")
        plt.tight_layout()
        plt.savefig(out_dir / "dialog_network.png", dpi=150)
        plt.close()
        print(f"[2-B] saved -> {out_dir / 'dialog_network.png'}")
    else:
        nodes = list(G.nodes)
        layout = {n: (0.5 + 0.42 * math.cos(2 * math.pi * i / len(nodes)),
                      0.5 + 0.42 * math.sin(2 * math.pi * i / len(nodes)))
                  for i, n in enumerate(nodes)}
        vis_nodes = {n: (*layout[n], max(6, 4 + deg[n] / 20),
                         "#c0392b" if n in dict(top10) else "#2980b9") for n in nodes}
        edges = [(a, b, d["weight"] / 40) for a, b, d in G.edges(data=True)]
        viz.svg_network(out_dir / "dialog_network.svg", "《红楼梦》人物对话网络（示例数据）",
                        vis_nodes, edges)
        print(f"[2-B] 无 matplotlib，改输出 SVG -> {out_dir / 'dialog_network.svg'}")


def main() -> None:
    out_dir = Path("output")
    save_report(out_dir)


if __name__ == "__main__":
    main()
