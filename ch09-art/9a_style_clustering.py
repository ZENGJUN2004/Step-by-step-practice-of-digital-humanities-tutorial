#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 9-A：绘画风格聚类（零依赖基线版）。

对应教材 9.1 数字人文视阈下的艺术研究、9.2 数字艺术史研究的工具与方法。
不训练 ResNet：用颜色与纹理统计特征 + KMeans 做风格聚类，作为深度学习的对照基线。
样例图由程序生成，是色块模拟，不是任何画家真迹。

用法：python 9a_style_clustering.py
产出：output/samples/*.png、features.csv、cluster_result.csv、
      confusion_matrix.csv、cluster_scatter.svg
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402

STYLES = {
    "莫奈": {"palette": [(120, 170, 190), (150, 190, 160), (200, 205, 170), (110, 150, 180)], "noise": 26, "ink": 0.0},
    "梵高": {"palette": [(235, 190, 60), (60, 110, 180), (220, 140, 50), (90, 150, 190)], "noise": 40, "ink": 0.0},
    "齐白石": {"palette": [(40, 40, 40), (90, 90, 90), (200, 200, 195), (175, 45, 40)], "noise": 18, "ink": 0.55},
    "徐悲鸿": {"palette": [(70, 65, 60), (130, 120, 105), (190, 185, 175), (100, 90, 80)], "noise": 22, "ink": 0.35},
}
SIZE = 32
PER_STYLE = 6


def make_image(style: str, seed: int) -> list[list[tuple[int, int, int]]]:
    cfg = STYLES[style]
    rng = random.Random(seed)
    palette = cfg["palette"]
    base = rng.choice(palette)
    rows: list[list[tuple[int, int, int]]] = []
    for y in range(SIZE):
        row = []
        for x in range(SIZE):
            if rng.random() < cfg["ink"]:
                c = (30, 30, 30)
            else:
                # 相邻位置相关，形成色块而非纯噪点
                pick = palette[(x // 8 + y // 8 + rng.randrange(3)) % len(palette)]
                if rng.random() < cfg["noise"] / 100:
                    pick = rng.choice(palette)
                c = tuple(min(255, max(0, v + rng.randint(-12, 12))) for v in pick)
            row.append(c)
        rows.append(row)
    # 柔化：与右、下邻居取平均，模拟笔触过渡
    return [[tuple(sum(rows[y + dy][x + dx][k] for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1))
                       if y + dy < SIZE and x + dx < SIZE) //
                    len([1 for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1))
                         if y + dy < SIZE and x + dx < SIZE]) for k in range(3))
             for x in range(SIZE)] for y in range(SIZE - 1)] + [rows[-1]]


def features(img: list[list[tuple[int, int, int]]]) -> list[float]:
    flat = [p for row in img for p in row]
    n = len(flat)
    r = sum(p[0] for p in flat) / n
    g = sum(p[1] for p in flat) / n
    b = sum(p[2] for p in flat) / n
    lum = [0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2] for p in flat]
    mean_l = sum(lum) / n
    contrast = math.sqrt(sum((v - mean_l) ** 2 for v in lum) / n)
    saturation = sum(max(p) - min(p) for p in flat) / n
    dark = sum(1 for p in flat if max(p) < 100) / n
    warm = sum(1 for p in flat if p[0] > p[2] + 25) / n
    edge = sum(abs(flat[i][0] - flat[i - 1][0]) for i in range(1, n) if i % len(img[0])) / n
    return [round(v, 3) for v in (r, g, b, contrast, saturation, dark, warm, edge)]


def zscore(matrix: list[list[float]]) -> list[list[float]]:
    cols = list(zip(*matrix))
    means = [sum(c) / len(c) for c in cols]
    stds = [math.sqrt(sum((v - m) ** 2 for v in c) / len(c)) or 1 for c, m in zip(cols, means)]
    return [[(v - m) / s for v, m, s in zip(row, means, stds)] for row in matrix]


def main() -> None:
    out = viz.ensure_dir("output")
    samples = viz.ensure_dir(out / "samples")
    names, feats, labels = [], [], []
    idx = 0
    for style in STYLES:
        for j in range(PER_STYLE):
            idx += 1
            img = make_image(style, seed=1000 + idx)
            viz.save_png(samples / f"{style}_{j+1:02d}.png", img)
            names.append(f"{style}_{j+1:02d}")
            feats.append(features(img))
            labels.append(style)
    viz.write_csv(out / "features.csv",
                  ["name", "gold", "r", "g", "b", "contrast", "saturation", "dark", "warm", "edge"],
                  [[n, g] + f for n, g, f in zip(names, labels, feats)])

    z = zscore(feats)
    pred, centers = viz.kmeans(z, k=len(STYLES), seed=42, iters=60)
    viz.write_csv(out / "cluster_result.csv", ["name", "gold", "cluster"],
                  [[n, g, c] for n, g, c in zip(names, labels, pred)])

    order = list(STYLES)
    matrix = [[sum(1 for g, p in zip(labels, pred) if g == gc and p == pc)
               for pc in range(len(order))] for gc in order]
    viz.write_csv(out / "confusion_matrix.csv", ["gold\\cluster"] + order,
                  [[gc] + matrix[i] for i, gc in enumerate(order)])

    # KMeans 的簇编号是任意的：按每个簇中出现最多的真实类别做标签映射，
    # 否则会把"簇 0 ≠ 莫奈"误算成分类错误。
    used: set[int] = set()
    mapping: dict[int, str] = {}
    for c in range(len(order)):
        counts = [sum(1 for g, p in zip(labels, pred) if g == g0 and p == c) for g0 in order]
        best = next(i for i in sorted(range(len(order)), key=lambda i: -counts[i]) if i not in used)
        mapping[c] = order[best]
        used.add(best)
    viz.write_csv(out / "cluster_label_map.csv", ["cluster", "mapped_style"],
                  [[c, mapping[c]] for c in sorted(mapping)])
    correct = sum(1 for g, p in zip(labels, pred) if mapping[p] == g)

    colors = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad"]
    pts = [(row[0], row[1], name, colors[pred[i]]) for i, (name, row) in enumerate(zip(names, z))]
    viz.svg_scatter(out / "cluster_scatter.svg", "绘画风格聚类（前两维标准化特征）",
                    pts, "R 均值（标准化）", "G 均值（标准化）")
    print(f"[samples] {len(names)} 张合成图 -> {samples}")
    print(f"[cluster] 簇大小 {[sum(1 for p in pred if p == i) for i in range(len(order))]}")
    print(f"[cluster] 簇→风格映射 {mapping}")
    print(f"[cluster] 标签映射后准确率 {correct}/{len(labels)} = {correct/len(labels):.1%}")
    print(f"[out] features.csv / cluster_result.csv / confusion_matrix.csv / cluster_scatter.svg")


if __name__ == "__main__":
    main()
