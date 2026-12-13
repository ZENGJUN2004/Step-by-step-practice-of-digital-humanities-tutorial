#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 2-A 零依赖版：词频统计 + TF-IDF 词汇漂移。

不需要 jieba/pandas/sklearn/wordcloud。用固定词典最长匹配分词，
手写 TF-IDF，图表由 common/viz.py 输出 SVG。

用法：
    python 2a_text_mining_lite.py
    python 2a_text_mining_lite.py --corpus data/hongloumeng_sample.txt

产出：
    output/top50.csv / output/feature_drift.csv
    output/word_freq.svg / output/drift.svg
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402

# 人物名与练习语料高频词；换成真实语料时可自行扩充
LEXICON = set("""
贾宝玉 林黛玉 薛宝钗 王熙凤 史湘云 贾母 袭人 晴雯 紫鹃 贾政 贾琏
探春 迎春 惜春 妙玉 刘姥姥 府中 院里 说道 只见 众人 无言 这一日
花园 诗词 宴饮 海棠 流水 春风 琴声 月光 笑语 亭台 竹影 丫鬟 绣帘 香炉 茶盏
仕途 官场 家道 抄检 病因 判案 田庄 债银 寒窗 流放 棺木 遗稿 旧仆 荒园 冷雨 孤灯 药方 算盘 契书
""".split())
STOP = set("的 了 在 是 我 有 和 就 不 人 都 一 一个 上 也 很 到 说 要 去 你 会 着 没有 看 好 自己 这 他 她 它 们 中 里 日 皆 是 因 数 前 旧 话 起 随 至 边 犹 与 及 为 把 被 又 仍 只 但 而 且".split())


def tokenize(text: str) -> list[str]:
    """固定词典最长匹配；未匹配到的单字丢弃（只保留实词）。"""
    out = []
    i = 0
    while i < len(text):
        hit = None
        for n in (4, 3, 2):
            w = text[i:i + n]
            if w in LEXICON:
                hit = w
                break
        if hit:
            out.append(hit)
            i += len(hit)
        else:
            ch = text[i]
            if "\u4e00" <= ch <= "\u9fff" and ch not in STOP:
                # 单字实词单独保留，便于发现未被词典覆盖的高频字
                out.append(ch)
            i += 1
    return [t for t in out if t not in STOP and len(t) > 1]


def split_chapters(text: str, n: int = 80) -> list[str]:
    parts = [p.strip() for p in re.split(r"第\s*[一二三四五六七八九十百零\d]+\s*回", text) if p.strip()]
    return parts[:n] if len(parts) >= n else parts


def tfidf_drift(docs: list[list[str]], split: int) -> list[list]:
    """手写 TF-IDF，返回按 drift 降序的 [词, 前半均值, 后半均值, 差值]。"""
    first, second = docs[:split], docs[split:2 * split]
    all_docs = first + second
    df = Counter()
    for d in all_docs:
        df.update(set(d))
    n = len(all_docs)
    idf = {w: math.log((n + 1) / (c + 1)) + 1 for w, c in df.items()}

    def avg_vec(group: list[list[str]]) -> dict[str, float]:
        acc = Counter()
        for d in group:
            if not d:
                continue
            for w, c in Counter(d).items():
                acc[w] += (c / len(d)) * idf[w]
        return {w: v / len(group) for w, v in acc.items()}

    fa, sa = avg_vec(first), avg_vec(second)
    words = set(fa) | set(sa)
    rows = [[w, round(fa.get(w, 0), 5), round(sa.get(w, 0), 5),
             round(sa.get(w, 0) - fa.get(w, 0), 5)] for w in words]
    return sorted(rows, key=lambda r: -r[3])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/hongloumeng_sample.txt")
    ap.add_argument("--output", default="output", type=Path)
    args = ap.parse_args()
    base = Path(args.corpus)
    if not base.exists():
        raise SystemExit(f"语料不存在：{base}；先运行 python data/generate_sample.py")

    text = base.read_text(encoding="utf-8")
    chapters = split_chapters(text)
    docs = [tokenize(c) for c in chapters]
    counter = Counter(w for d in docs for w in d)
    print(f"[load] {base.name}: {len(chapters)} 回, {sum(len(d) for d in docs)} token, {len(counter)} 词型")

    out = viz.ensure_dir(args.output)
    viz.write_csv(out / "top50.csv", ["word", "count"], counter.most_common(50))
    drift = tfidf_drift(docs, split=min(40, len(docs) // 2))
    viz.write_csv(out / "feature_drift.csv", ["word", "first40", "last40", "drift"], drift)

    top20 = counter.most_common(20)
    viz.svg_bar(out / "word_freq.svg", "Top-20 高频词",
                [w for w, _ in top20], [c for _, c in top20], "词", "频次")
    up = [r for r in drift if r[3] > 0][:10]
    down = [r for r in drift if r[3] < 0][-10:]
    viz.svg_bar(out / "drift.svg", "前后 40 回 TF-IDF 漂移（正=后期上升）",
                [r[0] for r in up + down], [r[3] for r in up + down], "词", "TF-IDF 差值")
    print(f"[out] top50.csv / feature_drift.csv / word_freq.svg / drift.svg -> {out}")
    print("[drift] 上升前 5：" + ", ".join(f"{r[0]}({r[3]:+.4f})" for r in up[:5]))
    print("[drift] 下降前 5：" + ", ".join(f"{r[0]}({r[3]:+.4f})" for r in reversed(down[-5:])))


if __name__ == "__main__":
    main()
