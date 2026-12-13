#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 8-B：新闻摘要与自动分类（零第三方依赖）。

读取 8-A 产出的 output/news_titles.csv，做两件事：
  1. 提取式摘要：有 content 列时按句打分取前两句；只有标题时做关键词压缩。
  2. 主题分类：五类关键词加权规则（政治/经济/文化/体育/科技），
     样例数据带 category 列，可计算混淆矩阵与准确率。

用法：
    python 8b_news_summary.py
    python 8b_news_summary.py --input output/news_titles.csv

产出：
    output/summary_table.csv
    output/confusion_matrix.csv
    output/confusion_matrix.svg
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402

CLASSES = ["政治", "经济", "文化", "体育", "科技"]

# 关键词 → 权重。权重体现判别力：专名权重高，泛词权重低。
RULES: dict[str, dict[str, int]] = {
    "政治": {"国务院": 3, "人大": 3, "条例": 2, "督查": 2, "治理": 2,
             "公共服务": 2, "民生": 2, "征求意见": 1, "会议": 1, "部署": 1,
             "城乡社区": 2, "专项": 1, "工作": 1},
    "经济": {"央行": 3, "金融": 2, "进出口": 3, "消费": 2, "价格指数": 3,
             "制造业": 2, "采购经理": 3, "自贸": 2, "销量": 2, "新能源": 2,
             "经济": 2, "贸易": 2, "总值": 2, "增长": 1, "市场": 1},
    "文化": {"美术馆": 3, "油画": 3, "古籍": 3, "非遗": 3, "博物馆": 3,
             "艺术": 2, "敦煌": 3, "洞窟": 2, "展览": 2, "双年展": 3,
             "传承": 2, "文物": 2, "古城": 2, "作品展": 2, "观众": 1},
    "体育": {"联赛": 3, "中超": 3, "冠军": 2, "冬奥": 3, "马拉松": 3,
             "国家队": 3, "球员": 2, "亚洲杯": 3, "预选赛": 3, "锦标赛": 3,
             "赛": 1, "球": 1, "名单": 1, "集训": 2, "开球": 2},
    "科技": {"大模型": 3, "半导体": 3, "人工智能": 3, "量子": 3,
             "开源": 3, "数据库": 3, "自然语言处理": 3, "代码": 2,
             "评测基准": 3, "芯片": 3, "算法": 2, "算力": 2,
             "原型机": 2, "训练": 1, "模型": 2},
}

STOP = {"的", "了", "在", "和", "与", "对", "为", "是", "发布", "公布", "举行", "开展", "今年", "新"}


def classify(title: str) -> str:
    scores = {c: 0 for c in CLASSES}
    for c, words in RULES.items():
        for w, weight in words.items():
            if w in title:
                scores[c] += weight
    best = max(scores.values())
    if best == 0:
        return "未分类"
    # 得分相同时按 CLASSES 顺序取前者，保证结果可复现
    return next(c for c in CLASSES if scores[c] == best)


def summarize(title: str, content: str = "") -> str:
    """提取式摘要：正文按句打分取前两句；无正文则压缩标题关键词。"""
    text = (content or "").strip()
    if text:
        sents = [s.strip() for s in re.split(r"[。！？；!?;]", text) if s.strip()]
        if not sents:
            return title[:50]
        words = re.findall(r"[\u4e00-\u9fa5A-Za-z0-9]+", text)
        freq = defaultdict(int)
        for w in words:
            if w not in STOP and len(w) > 1:
                freq[w] += 1
        ranked = sorted(sents, key=lambda s: -sum(freq[w] for w in re.findall(
            r"[\u4e00-\u9fa5A-Za-z0-9]+", s)))[:2]
        return "。".join(ranked)[:50] + ("。" if len("。".join(ranked)) <= 50 else "…")
    words = [w for w in re.findall(r"[\u4e00-\u9fa5A-Za-z0-9]+", title) if w not in STOP]
    return "".join(words[:12]) or title[:50]


def confusion_svg(path: Path, gold: list[str], pred: list[str]) -> None:
    n = len(CLASSES)
    cell, left, top = 62, 110, 90
    size = left + cell * n + 40
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        'viewBox="0 0 %d %d" font-family="Microsoft YaHei, SimHei, sans-serif">' % (size, size),
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<text x="{size/2:.0f}" y="34" text-anchor="middle" font-size="16" '
        'font-weight="bold" fill="#2c3e50">新闻主题分类混淆矩阵</text>',
        f'<text x="{left+cell*n/2:.0f}" y="{size-12}" text-anchor="middle" '
        'font-size="12" fill="#666">预测类别</text>',
    ]
    for j, c in enumerate(CLASSES):
        parts.append(f'<text x="{left+j*cell+cell/2:.0f}" y="{top-12}" text-anchor="middle" '
                     f'font-size="12" fill="#444">{html.escape(c)}</text>')
        parts.append(f'<text x="{left-12}" y="{top+j*cell+cell/2+4:.0f}" text-anchor="end" '
                     f'font-size="12" fill="#444" transform="rotate(-90 {left-12} {top+j*cell+cell/2:.0f})">'
                     f'{html.escape(c)}</text>')
    for i, gc in enumerate(CLASSES):
        row_total = sum(1 for g in gold if g == gc) or 1
        for j, pc in enumerate(CLASSES):
            cnt = sum(1 for g, p in zip(gold, pred) if g == gc and p == pc)
            ratio = cnt / row_total
            fill = f"rgb({int(255-155*ratio)},{int(255-95*ratio)},{int(255-155*ratio)})"
            x, y = left + j * cell, top + i * cell
            parts.append(f'<rect x="{x}" y="{y}" width="{cell-2}" height="{cell-2}" '
                         f'fill="{fill}" stroke="#ddd"/>')
            parts.append(f'<text x="{x+cell/2-1:.0f}" y="{y+cell/2+5:.0f}" '
                         f'text-anchor="middle" font-size="14" fill="#222">{cnt}</text>')
    parts.append("</svg>")
    viz.write_text(path, "\n".join(parts))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="output/news_titles.csv")
    args = ap.parse_args()
    src = Path(args.input)
    if not src.exists():
        raise SystemExit(f"找不到 {src}，请先运行 python 8a_news_crawler.py --offline")
    rows = viz.read_csv(src)

    table, gold, pred = [], [], []
    for r in rows:
        title = r.get("title", "")
        p = classify(title)
        g = r.get("category", "")
        s = summarize(title, r.get("content", ""))
        table.append([r.get("day", ""), title, s, g, p, "是" if g and g == p else ("否" if g else "未标注")])
        pred.append(p)
        gold.append(g)

    out = viz.ensure_dir("output")
    viz.write_csv(out / "summary_table.csv",
                  ["day", "title", "summary", "gold_category", "pred_category", "hit"], table)

    labeled = [(g, p) for g, p in zip(gold, pred) if g in CLASSES]
    matrix = [[sum(1 for g, p in labeled if g == gc and p == pc) for pc in CLASSES] for gc in CLASSES]
    viz.write_csv(out / "confusion_matrix.csv", ["gold\\pred"] + CLASSES,
                  [[gc] + matrix[i] for i, gc in enumerate(CLASSES)])
    confusion_svg(out / "confusion_matrix.svg", [g for g, _ in labeled], [p for _, p in labeled])

    acc = sum(1 for g, p in labeled if g == p) / len(labeled) if labeled else 0
    print(f"[summary] {len(table)} 条 -> {out / 'summary_table.csv'}")
    print(f"[classify] 有标注 {len(labeled)} 条，规则准确率 {acc:.1%}")
    print(f"[matrix] -> {out / 'confusion_matrix.csv'} / confusion_matrix.svg")
    for gc, row in zip(CLASSES, matrix):
        print(f"  {gc}: " + " ".join(f"{v:2d}" for v in row))


if __name__ == "__main__":
    main()
