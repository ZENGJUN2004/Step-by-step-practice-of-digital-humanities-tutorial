#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 11-A：基于物品的协同过滤（零依赖）。

对应教材 11.2 个性化推荐算法。用余弦相似度算物品间相似度，
对目标用户预测未评分物品并给出 Top-10；用留一法估计命中率。

用法：python 11a_recommender.py
产出：output/recommendations.csv、output/item_similarity.csv、
      output/evaluation.csv
"""
from __future__ import annotations

import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402


def load(path: str) -> dict[str, dict[str, float]]:
    data: dict[str, dict[str, float]] = defaultdict(dict)
    for r in viz.read_csv(path):
        data[r["user"]][r["item"]] = float(r["rating"])
    return dict(data)


def item_similarity(data: dict[str, dict[str, float]]) -> dict[str, dict[str, float]]:
    items = sorted({i for rec in data.values() for i in rec})
    co: dict[tuple[str, str], list[tuple[float, float]]] = defaultdict(list)
    for rec in data.values():
        for i in items:
            for j in items:
                if i < j and i in rec and j in rec:
                    co[(i, j)].append((rec[i], rec[j]))
    sim: dict[str, dict[str, float]] = {i: {} for i in items}
    for (i, j), pairs in co.items():
        if len(pairs) < 2:
            continue
        a = math.sqrt(sum(x * x for x, _ in pairs))
        b = math.sqrt(sum(y * y for _, y in pairs))
        s = sum(x * y for x, y in pairs) / (a * b) if a and b else 0
        sim[i][j] = sim[j][i] = round(s, 5)
    return sim


def predict(user_rec: dict[str, float], sim: dict[str, dict[str, float]],
            items: list[str], k: int = 10) -> list[tuple[str, float]]:
    mean = sum(user_rec.values()) / len(user_rec) if user_rec else 3.0
    out = []
    for item in items:
        if item in user_rec:
            continue
        weighted = [(sim[item][other], rating) for other, rating in user_rec.items()
                    if item in sim and other in sim[item]]
        den = sum(abs(s) for s, _ in weighted)
        score = sum(s * r for s, r in weighted) / den if den > 0 else mean
        out.append((item, round(score, 4)))
    return sorted(out, key=lambda x: -x[1])[:k]


def main() -> None:
    data = load("data/ratings.csv")
    items = sorted({i for rec in data.values() for i in rec})
    sim = item_similarity(data)
    viz.write_csv("output/item_similarity.csv", ["item_a", "item_b", "cosine"],
                  [[a, b, s] for a, nbr in sim.items() for b, s in nbr.items() if a < b])

    recs = []
    for u in sorted(data):
        for rank, (item, score) in enumerate(predict(data[u], sim, items), 1):
            recs.append([u, rank, item, score])
    viz.write_csv("output/recommendations.csv", ["user", "rank", "item", "score"], recs)

    # 留一法：把每位用户最后一条评分隐藏，在剩余数据上重算相似度与推荐
    held, reduced = {}, {}
    for u in sorted(data):
        r = dict(data[u])
        last = list(r)[-1]
        held[u] = (last, r[last])
        del r[last]
        reduced[u] = r
    sim2 = item_similarity(reduced)
    items2 = sorted({i for rec in reduced.values() for i in rec})
    hits, candidates = 0, []
    for u, (item, _) in held.items():
        rec = predict(reduced[u], sim2, items2, k=3)
        candidates.append(len(rec))
        hits += int(item in [x[0] for x in rec])
    rate = hits / len(held)
    viz.write_csv("output/evaluation.csv", ["metric", "value"],
                  [["用户数", len(data)], ["物品数", len(items)],
                   ["评分条数", sum(len(r) for r in data.values())],
                   ["留一法命中数@3", hits], ["命中率@3", round(rate, 4)]])
    print(f"[data] {len(data)} 用户 / {len(items)} 物品 / {sum(len(r) for r in data.values())} 条评分")
    print(f"[eval] 留一法命中率@3 = {hits}/{len(held)} = {rate:.1%}")
    print("[sample] u01 Top-5: " + ", ".join(f"{r[2]}({r[3]:.3f})" for r in recs[:5]))
    print("[out] output/recommendations.csv / item_similarity.csv / evaluation.csv")


if __name__ == "__main__":
    main()
