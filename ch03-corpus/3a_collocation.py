#!/usr/bin/env python3
"""
Exercise 3-A: 语料库搭配词统计（Collocation）
对应教材 3.1 语料库建设、3.2 搭配统计

纯 Python 实现（不依赖 AntConc）：
  - jieba 分词
  - 在关键词左右 ±N 词窗口内统计搭配词
  - 计算互信息（MI）作为搭配强度指标
  - 输出 CSV + 柱状图

用法:
    pip install jieba matplotlib
    python 3a_collocation.py --keyword 雨 --window 5
    python 3a_collocation.py --keyword 雨 --corpus data/sample_corpus.txt
"""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

import jieba
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
# 分词与清理
# ---------------------------------------------------------------------------
def tokenize(text: str) -> list[str]:
    """jieba 分词，保留标点作为分隔，过滤单字符停用词。"""
    tokens = jieba.lcut(text)
    # 过滤纯标点与单字（如 "的""了"）
    tokens = [
        t for t in tokens
        if t not in "，。！？、；：""''「」『』（）【】\n\r\t ，。！？"
        and len(t) > 1
        and not re.fullmatch(r"[，。！？、；：“”‘’「」『』（）【】\s]+", t)
    ]
    return tokens


# ---------------------------------------------------------------------------
# 搭配词统计
# ---------------------------------------------------------------------------
def find_collocations(tokens: list[str], keyword: str, window: int = 5) -> list[tuple[str, int, int]]:
    """
    在 keyword 出现位置左右 ±window 个词内，统计所有搭配词及其距离。
    返回: [(collocate, count, distance), ...]
    """
    # 找出 keyword 的所有位置
    positions = [i for i, t in enumerate(tokens) if t == keyword]
    counter: Counter = Counter()
    dist_sum: dict[str, int] = {}

    for pos in positions:
        for offset in range(-window, window + 1):
            if offset == 0:
                continue
            j = pos + offset
            if 0 <= j < len(tokens):
                word = tokens[j]
                if word == keyword:
                    continue
                counter[word] += 1
                dist_sum[word] = dist_sum.get(word, 0) + abs(offset)

    results = []
    for word, count in counter.most_common():
        avg_dist = dist_sum[word] / count
        results.append((word, count, int(round(avg_dist))))
    return results


def compute_mi(tokens: list[str], keyword: str, results: list[tuple[str, int, int]], window: int = 5) -> list[dict]:
    """
    简化互信息计算：MI = log2( N * n_xy / (n_x * n_y) )
    其中 N=总词数, n_x=keyword 总数, n_y=搭配词总数, n_xy=共现数
    """
    total = len(tokens)
    n_kw = tokens.count(keyword)
    out = []
    for word, count, dist in results:
        n_word = tokens.count(word)
        if n_kw == 0 or n_word == 0 or count == 0:
            continue
        mi = __import__("math").log2((total * count) / (n_kw * n_word))
        out.append({
            "collocate": word,
            "count": count,
            "avg_distance": dist,
            "mi": round(mi, 4),
        })
    return out


# ---------------------------------------------------------------------------
# 柱状图
# ---------------------------------------------------------------------------
def make_bar_chart(rows: list[dict], out_path: Path, top_n: int = 15) -> None:
    rows = rows[:top_n]
    if not rows:
        print("[chart] no collocations to plot")
        return
    labels = [r["collocate"] for r in rows]
    counts = [r["count"] for r in rows]
    mis = [r["mi"] for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    ax1.barh(labels, counts, color="steelblue")
    ax1.set_xlabel("共现次数")
    ax1.set_title(f"Top-{top_n} 搭配词（共现频次）")
    ax1.invert_yaxis()

    ax2.barh(labels, mis, color="coral")
    ax2.set_xlabel("互信息 MI")
    ax2.set_title(f"Top-{top_n} 搭配词（互信息）")
    ax2.invert_yaxis()

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"[chart] saved -> {out_path}")


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="3-A 搭配词统计")
    ap.add_argument("--keyword", default="雨", help="要查搭配的词（默认：雨）")
    ap.add_argument("--window", type=int, default=5, help="搭配窗口（默认 ±5 词）")
    ap.add_argument("--corpus", default="data/sample_corpus.txt", help="语料路径")
    ap.add_argument("--output", default="output", type=Path, help="输出目录")
    args = ap.parse_args()

    corpus_path = Path(args.corpus)
    if not corpus_path.exists():
        raise SystemExit(f"corpus not found: {corpus_path}")

    text = corpus_path.read_text(encoding="utf-8")
    tokens = tokenize(text)
    print(f"[load] {corpus_path.name}: {len(tokens)} tokens")
    print(f"[keyword] '{args.keyword}' 出现 {tokens.count(args.keyword)} 次")

    if tokens.count(args.keyword) == 0:
        print(f"keyword '{args.keyword}' 不在语料中，请换一个关键词。")
        return

    # 搭配词
    results = find_collocations(tokens, args.keyword, args.window)
    rows = compute_mi(tokens, args.keyword, results, args.window)
    rows.sort(key=lambda r: -r["mi"])

    # 写 CSV
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"collocations_{args.keyword}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["collocate", "count", "avg_distance", "mi"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"[csv] saved -> {csv_path}")

    # 柱状图
    chart_path = out_dir / f"collocations_{args.keyword}.png"
    make_bar_chart(rows, chart_path, top_n=15)

    # 打印 Top-10
    print(f"\n[Top-10 搭配词（按 MI 排序）]")
    for r in rows[:10]:
        print(f"  {r['collocate']:<8s}  共现 {r['count']:>3d}  平均距离 {r['avg_distance']}  MI {r['mi']}")


if __name__ == "__main__":
    main()
