#!/usr/bin/env python3
"""
Exercise 4-A: LDA 主题建模（LDA Topic Modeling）
对应教材 4.2 主题模型、4.3 文学量化

用 gensim 对现代诗语料做 LDA，输出 5 个主题各 Top-20 词 + 雷达图。
用法:
    pip install gensim jieba matplotlib
    python 4a_lda_topics.py
    # 结果在 output/
"""
import argparse
import re
import json
from pathlib import Path

import jieba
import gensim
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


# 停用词（可扩展）
STOPWORDS = set(
    "的 了 在 是 我 你 他 她 它 这 那 有 不 也 就 都 而 但 却 于 与 或 "
    "和 个 一 人 之 其 等 着 还 又 要 会 能 可 这 那 来 去 说 想 是 不是 "
    "没有 很 太 更 最 只 被 把 对 从 向 往 里 外 中 上 下 前 后 大 小 "
    "时 时候 时候 时候 时候 时候 时候 时候".split()
)


def load_poems(path: Path) -> list[dict]:
    """
    从 sample_poems.txt 加载诗歌。
    格式：【作者《诗名》（年份）】\n诗行...
    """
    text = path.read_text(encoding="utf-8")
    # 按 【...】 分割
    parts = re.split(r"【(.+?)】", text)
    poems = []
    for i in range(1, len(parts), 2):
        header = parts[i].strip()
        body = parts[i + 1].strip() if i + 1 < len(parts) else ""
        # 解析 header: 作者《诗名》（年份）
        m = re.match(r"(.+?)《(.+?)》\s*（?(\d{4})）?", header)
        if m:
            author, title, year = m.group(1), m.group(2), m.group(3)
        else:
            author, title, year = "未知", header, ""
        # 去掉空行，保留诗行
        lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
        if lines:
            poems.append({
                "author": author,
                "title": title,
                "year": year,
                "text": "\n".join(lines),
            })
    return poems


def tokenize(text: str) -> list[str]:
    """jieba 分词 + 去停用词。"""
    tokens = jieba.lcut(text)
    tokens = [
        t for t in tokens
        if t not in STOPWORDS
        and len(t) > 1
        and not re.fullmatch(r"[\d\s，。！？、；：""''「」『』（）【】…·]+", t)
    ]
    return tokens


def make_lda(poems: list[dict], num_topics: int = 5) -> gensim.models.ldamodel.LdaModel:
    """用 gensim 建 LDA 模型。"""
    print(f"[lda] building model with {num_topics} topics …")
    # 文档列表
    docs = [tokenize(p["text"]) for p in poems]
    # 过滤空文档
    docs = [d for d in docs if d]
    print(f"[lda] {len(docs)} docs, {sum(len(d) for d in docs)} total tokens")

    # gensim 预处理
    dictionary = gensim.corpora.Dictionary(docs)
    corpus = [dictionary.doc2bow(doc) for doc in docs]

    model = gensim.models.LdaModel(
        corpus=corpus,
        id2word=dictionary,
        num_topics=num_topics,
        passes=20,
        random_state=42,
    )
    return model


def get_topic_words(model: gensim.models.ldamodel.LdaModel, top_n: int = 20) -> list[list[str]]:
    """提取每个主题的 Top-N 词。"""
    topic_words = []
    for i in range(model.num_topics):
        words = [w for w, _ in model.show_topic(i, topn=top_n)]
        topic_words.append(words)
    return topic_words


def make_radar_chart(topic_words: list[list[str]], out_path: Path) -> None:
    """
    雷达图：每个主题取 Top-6 词，比较词频分布。
    由于不同主题词不同，改为画"主题词频率热力雷达"。
    """
    # 取所有主题的 Top-6 词
    all_top = []
    for tw in topic_words:
        all_top.extend(tw[:6])
    # 去重，保留顺序
    seen = set()
    unique_words = []
    for w in all_top:
        if w not in seen:
            unique_words.append(w)
            seen.add(w)

    # 每个主题下这些词的存在性（0 或 1，简化为"出现=1"）
    n_topics = len(topic_words)
    n_words = len(unique_words)
    if n_words == 0:
        print("[radar] no words to plot")
        return

    # 角度
    angles = np.linspace(0, 2 * np.pi, n_words, endpoint=False).tolist()
    angles += angles[:1]

    # 每个主题的值（该主题 Top-6 中词出现=1，否则=0）
    topic_values = []
    for i, tw in enumerate(topic_words):
        top6 = set(tw[:6])
        vals = [1.0 if w in top6 else 0.0 for w in unique_words]
        vals += vals[:1]
        topic_values.append(vals)

    # 画图
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    colors = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12", "#9b59b6"]

    for i, tv in enumerate(topic_values):
        ax.plot(angles, tv, color=colors[i % len(colors)], linewidth=2,
                label=f"主题 {i+1}")
        ax.fill(angles, tv, color=colors[i % len(colors)], alpha=0.15)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(unique_words, fontsize=9)
    ax.set_title("LDA 主题雷达图（Top-6 词）", pad=20, fontsize=13)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
    ax.set_ylim(0, 1.2)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[radar] saved -> {out_path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/sample_poems.txt")
    ap.add_argument("--num-topics", type=int, default=5)
    ap.add_argument("--top-n", type=int, default=20)
    ap.add_argument("--output", default="output", type=Path)
    args = ap.parse_args()

    corpus_path = Path(args.corpus)
    if not corpus_path.exists():
        raise SystemExit(f"corpus not found: {corpus_path}")

    poems = load_poems(corpus_path)
    print(f"[load] {corpus_path.name}: {len(poems)} poems")

    model = make_lda(poems, args.num_topics)
    topic_words = get_topic_words(model, args.top_n)

    # 输出 JSON
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    result = {
        "num_topics": args.num_topics,
        "top_n": args.top_n,
        "topics": [
            {"id": i, "words": tw} for i, tw in enumerate(topic_words)
        ],
        "poems": [
            {"author": p["author"], "title": p["title"], "year": p["year"]}
            for p in poems
        ],
    }
    json_path = out_dir / "lda_topics.json"
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[json] saved -> {json_path}")

    # 雷达图
    radar_path = out_dir / "lda_radar.png"
    make_radar_chart(topic_words, radar_path)

    # 打印
    for i, tw in enumerate(topic_words):
        print(f"\n[主题 {i+1}] Top-{args.top_n}:")
        print("  " + "、".join(tw))


if __name__ == "__main__":
    main()
