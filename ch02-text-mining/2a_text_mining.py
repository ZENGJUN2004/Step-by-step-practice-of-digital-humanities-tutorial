#!/usr/bin/env python3
"""
Exercise 2-A: 文本挖掘入门（词云 + TF-IDF 词汇漂移）
对应教材 2.4 文本挖掘、2.6 数据库化
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

import jieba
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from wordcloud import WordCloud


STOPWORDS = set(
    "的 了 在 是 我 有 和 就 不 人 都 一 一个 上 也 很 到 说 要 去 你 会 着 没有 看 好 自己 这 他 她 它们 他们 她们 它们 它 她 他 你 我 们 你 你 你".split()
)


def load_corpus(path: Path) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def split_chapters(text: str, n=80) -> list[str]:
    """粗略按'回'切分。若语料无明确标记，均分为 n 段。"""
    parts = re.split(r"第\s*[一二三四五六七八九十百零\d]+\s*回", text)
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) >= n:
        return parts[:n]
    # fallback: even split
    seg = max(1, len(text) // n)
    return [text[i : i + seg] for i in range(0, len(text), seg)]


def tokenize(chapters: list[str]) -> list[list[str]]:
    docs = []
    for ch in chapters:
        tokens = jieba.lcut(ch)
        tokens = [t for t in tokens if t not in STOPWORDS and len(t) > 1]
        docs.append(tokens)
    return docs


def make_wordcloud(docs: list[list[str]], out: Path) -> None:
    counter: Counter = Counter()
    for d in docs:
        counter.update(d)
    wc = WordCloud(
        font_path="msyh.ttc",  # 中文需指定字体；Windows 默认 msyh.ttc
        width=1200,
        height=800,
        background_color="white",
    ).generate_from_frequencies(dict(counter))
    out.parent.mkdir(parents=True, exist_ok=True)
    wc.to_file(out)
    print(f"[wordcloud] saved -> {out}")


def top_n(docs: list[list[str]], n=50, out: Path = None) -> pd.DataFrame:
    counter: Counter = Counter()
    for d in docs:
        counter.update(d)
    df = pd.DataFrame(counter.most_common(n), columns=["word", "count"])
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False, encoding="utf-8-sig")
        print(f"[top50] saved -> {out}")
    return df


def tfidf_drift(docs: list[list[str]], split=40) -> pd.DataFrame:
    """比较前半与后半的 TF-IDF 特征词漂移"""
    first = [" ".join(d) for d in docs[:split]]
    second = [" ".join(d) for d in docs[split : 2 * split]]
    vec = TfidfVectorizer(max_features=200)
    mat = vec.fit_transform(first + second)
    terms = vec.get_feature_names_out()
    first_avg = mat[:split].mean(axis=0).A1
    second_avg = mat[split:].mean(axis=0).A1
    drift = second_avg - first_avg
    df = pd.DataFrame(
        {
            "word": terms,
            "first40": first_avg,
            "last40": second_avg,
            "drift": drift,
        }
    ).sort_values("drift", ascending=False)
    return df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/hongloumeng_80.txt")
    ap.add_argument("--output", default="output", type=Path)
    args = ap.parse_args()

    base = Path(args.corpus)
    if not base.exists():
        raise SystemExit(f"corpus not found: {base}")

    text = load_corpus(base)
    chapters = split_chapters(text, 80)
    docs = tokenize(chapters)
    print(f"[load] {base.name}: {len(chapters)} chapters, {sum(len(d) for d in docs)} tokens")

    out_dir = Path(args.output)
    make_wordcloud(docs, out_dir / "wordcloud.png")
    top_n(docs, 50, out_dir / "top50.csv")
    drift = tfidf_drift(docs, split=40)
    out_dir.mkdir(parents=True, exist_ok=True)
    drift.to_csv(out_dir / "feature_drift.csv", index=False, encoding="utf-8-sig")
    print(f"[drift] saved -> {out_dir / 'feature_drift.csv'}")

    # 写一个小的 report 模板
    report = out_dir / "report.md"
    report.write_text(
        "# 2-A 分析小结\n\n"
        f"- 语料：{base.name}\n"
        f"- 总 token 数：{sum(len(d) for d in docs)}\n\n"
        "## 词云观察\n（请补写 200 字）\n\n"
        "## 前后 40 回特征词漂移\n"
        f"- 最显著上升词：{drift['word'].iloc[0]}\n"
        f"- 最显著下降词：{drift['word'].iloc[-1]}\n\n"
        "（请补写 300 字分析）\n",
        encoding="utf-8",
    )
    print(f"[report] template saved -> {report}")


if __name__ == "__main__":
    main()
