#!/usr/bin/env python3
"""
Exercise 4-B: 情感曲线（Sentiment Curve）
对应教材 4.4 情感计算、4.5 小说量化

用 SnowNLP 对小说逐章打分，画情感曲线。
用法:
    pip install snownlp matplotlib
    python 4b_sentiment_curve.py
    # 结果在 output/
"""
import argparse
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

try:
    from snownlp import SnowNLP
except ImportError:
    SnowNLP = None


# ---------------------------------------------------------------------------
# 分章
# ---------------------------------------------------------------------------
def split_chapters(text: str) -> list[tuple[str, str]]:
    """按"第X章"切分，返回 [(章标题, 章正文), ...]。"""
    parts = re.split(r"(第[一二三四五六七八九十百零\d]+章\s*\S*)", text)
    # parts: ['', '第一章  白鹿原', '正文...', '第二章', '正文...', ...]
    chapters = []
    i = 1
    while i < len(parts):
        title = parts[i].strip()
        body = parts[i + 1] if i + 1 < len(parts) else ""
        body = body.strip()
        if title and body:
            chapters.append((title, body))
        i += 2
    return chapters


# ---------------------------------------------------------------------------
# 情感打分
# ---------------------------------------------------------------------------
def score_chapters(chapters: list[tuple[str, str]]) -> list[float]:
    """对每章做情感打分，返回 [0-1 分数] 列表。"""
    if SnowNLP is None:
        print("[warn] SnowNLP 未安装，使用简化词表打分。")
        return _simple_score(chapters)

    scores = []
    for _, body in chapters:
        s = SnowNLP()
        # 把长文本截断，避免 OOM
        text = body[:5000]
        if not text.strip():
            scores.append(0.5)
            continue
        try:
            score = float(s.sentiments(text))
            scores.append(score)
        except Exception as e:
            print(f"[warn] SnowNLP 打分失败 ({e})，回退简化打分")
            scores.extend(_simple_score(chapters))
            return scores
    return scores


# 简化情感词表（当 SnowNLP 不可用时）
POSITIVE = set("好 喜 乐 笑 欢 快 甜 暖 爱 盼 希望 光 亮 开 爽 舒服 安心 放心 和气 温柔".split())
NEGATIVE = set("苦 痛 悲 哀 死 亡 恨 恶 怕 慌 急 乱 闷 烦 累 累 累 累".split())


def _simple_score(chapters: list[tuple[str, str]]) -> list[float]:
    """简化版：正负词频次差 / 总词频，映射到 0-1。"""
    scores = []
    for _, body in chapters:
        # 粗略分词（按中文字符 + 双字词）
        import jieba
        tokens = [t for t in jieba.lcut(body) if len(t) > 1]
        pos = sum(1 for t in tokens if t in POSITIVE)
        neg = sum(1 for t in tokens if t in NEGATIVE)
        total = pos + neg
        if total == 0:
            scores.append(0.5)
        else:
            scores.append(pos / total)
    return scores


# ---------------------------------------------------------------------------
# 画曲线
# ---------------------------------------------------------------------------
def make_curve(scores: list[float], titles: list[str], out_path: Path) -> None:
    """画情感曲线（折线图）。"""
    fig, ax = plt.subplots(figsize=(12, 5))
    x = list(range(len(scores)))

    ax.plot(x, scores, marker="o", color="steelblue", linewidth=2, markersize=8)
    ax.fill_between(x, 0, scores, alpha=0.15, color="steelblue")
    ax.axhline(0.5, color="gray", linestyle="--", alpha=0.5, label="中性线 (0.5)")

    # 标注章节标题
    step = max(1, len(titles) // 10)
    for i in range(0, len(titles), step):
        ax.annotate(titles[i], (i, scores[i]), textcoords="offset points",
                    xytext=(0, 12), fontsize=8, ha="center", color="gray")

    ax.set_xlim(-0.5, len(scores) - 0.5)
    ax.set_ylim(0, 1)
    ax.set_xticks(x)
    ax.set_xticklabels([f"第{i+1}章" for i in x], fontsize=8, rotation=45, ha="right")
    ax.set_ylabel("情感分数 (0=负面, 1=正面)")
    ax.set_title("《白鹿原》（节选）逐章情感曲线", fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[chart] saved -> {out_path}")


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--novel", default="data/sample_novel.txt")
    ap.add_argument("--output", default="output", type=Path)
    args = ap.parse_args()

    novel_path = Path(args.novel)
    if not novel_path.exists():
        raise SystemExit(f"novel not found: {novel_path}")

    text = novel_path.read_text(encoding="utf-8")
    chapters = split_chapters(text)
    if not chapters:
        print("未检测到章节，全文作为一章处理")
        chapters = [("全文", text)]

    print(f"[load] {novel_path.name}: {len(chapters)} chapters")
    for title, _ in chapters:
        print(f"  {title}")

    titles = [t for t, _ in chapters]
    scores = score_chapters(chapters)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    chart_path = out_dir / "sentiment_curve.png"
    make_curve(scores, titles, chart_path)

    # 打印
    print("\n[情感曲线]")
    for t, s in zip(titles, scores):
        bar = "█" * int(s * 20)
        print(f"  {t:<12s}  {s:.3f}  {bar}")

    print(f"\n[tip] 查看 {chart_path} 看情感曲线图。")


if __name__ == "__main__":
    main()
