#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 4-B：逐章情感曲线（离线词典版）。

原版 4b_sentiment_curve.py 依赖 SnowNLP / jieba / matplotlib。本版用内置
情感词表对每章做加权计数，输出 SVG 曲线与明细 CSV，零第三方依赖。

注意：词典法不等于 SnowNLP 的统计模型，分数只用于比较同一作品内部各章。

用法：python 4b_sentiment_lite.py --novel data/sample_novel.txt
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz

# 情感词表：按样例小说的用词挑选，命中即计数（不按字拆分）
POSITIVE = {
    "亮", "温柔", "和气", "齐整", "舒服", "安心", "放心", "丰收", "壮", "喜",
    "乐", "笑", "欢", "快", "甜", "暖", "爱", "希望", "光明", "明亮", "温暖",
    "器重", "对", "好", "干净", "笑意", "欢喜", "高兴", "热闹", "喜庆",
}
NEGATIVE = {
    "难", "难过", "苦", "痛", "悲", "哀", "死", "亡", "恨", "恶", "怕", "慌",
    "急", "乱", "闷", "烦", "累", "不痛快", "不踏实", "不对付", "不舒服",
    "石头", "风大", "雨大", "嫌", "灰蒙蒙", "腥气", "光秃秃", "呜呜", "破旧",
    "剥落", "疲惫", "孤独", "黑夜", "黑暗", "沉默", "冷", "哭", "怕人", "心高",
    "卷进去", "不接话",
}
NEGATORS = {"不", "没", "无", "别", "莫"}


def split_chapters(text: str) -> list[tuple[str, str]]:
    parts = re.split(r"(第[一二三四五六七八九十百零\d]+章\s*\S*)", text)
    chapters = []
    i = 1
    while i < len(parts):
        title, body = parts[i].strip(), parts[i + 1].strip() if i + 1 < len(parts) else ""
        if title and body:
            chapters.append((title, body))
        i += 2
    return chapters


def score_text(body: str) -> tuple[float, int, int, list[str]]:
    """统计情感词命中；否定词紧邻正面词时翻转 polarity。"""
    pos_hits: Counter = Counter()
    neg_hits: Counter = Counter()
    for word in POSITIVE | NEGATIVE:
        n = body.count(word)
        if n:
            (pos_hits if word in POSITIVE else neg_hits)[word] += n
    # 粗略翻转：正面词前有"不/没"且紧邻时，改计为负面
    for word in POSITIVE:
        for m in re.finditer(re.escape(word), body):
            start = max(0, m.start() - 2)
            if any(t in NEGATORS for t in body[start:m.start()]):
                pos_hits[word] -= 1
                neg_hits["不" + word] += 1
    pos = max(0, sum(pos_hits.values()))
    neg = max(0, sum(neg_hits.values()))
    total = pos + neg
    score = pos / total if total else 0.5
    ev = [f"{w}×{pos_hits[w]}" for w in pos_hits if pos_hits[w] > 0]
    ev += [f"{w}×{neg_hits[w]}" for w in neg_hits if neg_hits[w] > 0]
    return round(score, 4), pos, neg, ev


def main() -> None:
    ap = argparse.ArgumentParser(description="4-B 情感曲线（离线词典版）")
    ap.add_argument("--novel", default="data/sample_novel.txt")
    args = ap.parse_args()

    text = Path(args.novel).read_text(encoding="utf-8")
    chapters = split_chapters(text) or [("全文", text)]
    rows = []
    for title, body in chapters:
        s, pos, neg, ev = score_text(body)
        rows.append([title, s, pos, neg, "；".join(ev)])
        print(f"  {title:<12s} {s:.3f}  正{pos:>2d}/负{neg:>2d}  {'；'.join(ev[:6])}")

    out = Path("output")
    viz.ensure_dir(out)
    viz.write_csv(out / "sentiment_scores.csv",
                  ["chapter", "score", "positive_hits", "negative_hits", "evidence"], rows)
    titles = [r[0] for r in rows]
    scores = [r[1] for r in rows]
    viz.svg_line(out / "sentiment_curve.svg", "《白鹿原》（节选）逐章情感曲线",
                 {"情感分数": (list(range(1, len(scores) + 1)), scores)},
                 "章节序号", "情感分数（0=负面，1=正面）", width=900, height=460)
    viz.write_text(out / "sentiment_chapter_labels.csv",
                   "\n".join(f"{i},{t}" for i, t in enumerate(titles, 1)) + "\n")
    print(f"\n[out] {len(rows)} 章 -> output/sentiment_curve.svg / sentiment_scores.csv")


if __name__ == "__main__":
    main()
