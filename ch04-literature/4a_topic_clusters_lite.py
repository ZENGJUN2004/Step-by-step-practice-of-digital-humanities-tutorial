#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 4-A：现代诗主题分析（离线轻量版）。

原版 4a_lda_topics.py 依赖 gensim/jieba/matplotlib，做的是概率主题模型 LDA。
本版改用 TF-IDF + KMeans 做**主题聚类**，并明确不冒充 LDA：
聚类给出的是"哪些诗共享词汇特征"，不是"每首诗属于哪个概率主题的分布"。

零第三方依赖。用法：
    python 4a_topic_clusters_lite.py --num-topics 5
"""
from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz

STOP_CHARS = set("的了在我你他她它这那有不为也就都而且于与或和个一人之其等"
                 "着还又要会能可来去说想很太更最只被把对从向往往里外中上下前后时候每并"
                 "是没吗呀啊呢吧么此其已曾将被让使再又仍仅便即亦于"
                 "们着过地得也就都而且则之乎者焉哉兮")
# 人工确认的二字词表：只把这些二字组当特征，避免"头看""们走"一类跨词噪声。
VALID_WORDS = set("""
孤独 呼吸 希望 黑暗 自由 记忆 明亮 行走 看见 沉默 黑色 梦见 阳光 世界 青春
温暖 古老 生长 季节 眼睛 天空 透明 泥土 叶子 感受 脚印 寂静 灰色 燃烧 黑夜
光明 永恒 相信 如果 阵风 抬头 自己 走进 渴望 伤痕 朋友 相信 抖动 倒塌 哭泣
呼喊 流逝 凝固 黎明 绝望 苍老 失去 风中 雨中 攀附 枝头 单调 木棉 形象 地下
云里 寒潮 风雷 霹雳 雨露 方向 山峰 高耸 洁白 孤傲 仰视 赞美 走近 等待 河滩
疲惫 叹息 屋檐 花朵 簇新 理想 婴儿 泪和 土地 胸膛 很近 很远 雪地 雪盖 白色
尘埃 天地 归宿 避免 结束 人群 理解 改变 早晨 露水 午后 黄昏 晚霞 深夜 星光
奔跑 脚步 跳跃 身影 放声 无声 梦想 灰烬 证据 存在 欺骗 悲伤 心急 忧郁 镇静
快乐 日子 过去 未来 秋天 风凉 落下 旋转 飘零 收获 离别 头发 美丽 痛苦 玫瑰
梦醒 城市 笼子 空气 衣服 时间 河流 尽头 起点 现在 真实 星亮 柔软 坚硬 一体
分离 母亲 玻璃 温柔 寒冷 星光 露水 冰雪
""".split())
COLORS = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad", "#d35400"]


def load_poems(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"【(.+?)】", text)
    poems = []
    for i in range(1, len(parts), 2):
        header = parts[i].strip()
        body = parts[i + 1].strip() if i + 1 < len(parts) else ""
        m = re.match(r"(.+?)《(.+?)》\s*（?(\d{4})）?", header)
        author, title, year = (m.group(1), m.group(2), m.group(3)) if m else ("未知", header, "")
        lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
        if lines:
            poems.append({"author": author, "title": title, "year": year,
                          "text": "\n".join(lines)})
    return poems


def tokenize(text: str) -> list[str]:
    """取连续汉字中的二字组，丢弃含虚词的组合；零依赖近似分词。"""
    out = []
    for seg in re.findall(r"[\u4e00-\u9fff]+", text):
        for i in range(len(seg) - 1):
            bg = seg[i:i + 2]
            if bg in VALID_WORDS and not any(ch in STOP_CHARS for ch in bg):
                out.append(bg)
    return out


def tfidf_matrix(docs: list[list[str]]) -> tuple[list[dict], list[str]]:
    n = len(docs)
    df = Counter()
    for d in docs:
        df.update(set(d))
    vocab = [w for w, c in df.items() if c >= 2]
    idx = {w: i for i, w in enumerate(vocab)}
    mat = []
    for d in docs:
        tf = Counter(w for w in d if w in idx)
        vec = {w: (1 + math.log(c)) * math.log((n + 1) / (df[w] + 1))
               for w, c in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        mat.append({idx[w]: v / norm for w, v in vec.items()})
    return mat, vocab


def dense(vec: dict, dim: int) -> list[float]:
    return [vec.get(i, 0.0) for i in range(dim)]


def cluster(mat: list[dict], dim: int, k: int) -> list[int]:
    points = [dense(v, dim) for v in mat]
    labels, _ = viz.kmeans(points, k=k, seed=42, iters=50)
    return labels


def topic_words(mat: list[dict], vocab: list[str], labels: list[int], k: int,
                top_n: int) -> list[list[tuple[str, float]]]:
    sums = [Counter() for _ in range(k)]
    for vec, lab in zip(mat, labels):
        for i, v in vec.items():
            sums[lab][i] += v
    result = []
    for c in sums:
        ranked = sorted(c.items(), key=lambda x: -x[1])[:top_n]
        result.append([(vocab[i], round(score, 4)) for i, score in ranked])
    return result


def svg_radar(path: Path, topics: list[list[tuple[str, float]]]) -> None:
    """每簇取 Top-6 词，画共现雷达图（0/1 表示是否进入该簇 Top-6）。"""
    words = []
    for tw in topics:
        for w, _ in tw[:6]:
            if w not in words:
                words.append(w)
    n = max(len(words), 1)
    cx, cy, r = 300, 290, 200
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="620" height="620" '
             'viewBox="0 0 620 620" font-family="Microsoft YaHei, SimHei, sans-serif">',
             '<rect width="100%" height="100%" fill="#ffffff"/>',
             '<text x="310" y="30" text-anchor="middle" font-size="16" '
             'font-weight="bold" fill="#2c3e50">主题聚类雷达图（各簇 Top-6 词）</text>']
    for ring in (0.5, 1.0):
        pts = " ".join(
            f"{cx + r*ring*math.cos(-math.pi/2 + 2*math.pi*i/n):.1f},"
            f"{cy + r*ring*math.sin(-math.pi/2 + 2*math.pi*i/n):.1f}"
            for i in range(n))
        parts.append(f'<polygon points="{pts}" fill="none" stroke="#ddd"/>')
    for i, w in enumerate(words):
        a = -math.pi / 2 + 2 * math.pi * i / n
        parts.append(f'<line x1="{cx}" y1="{cy}" '
                     f'x2="{cx+r*math.cos(a):.1f}" y2="{cy+r*math.sin(a):.1f}" stroke="#eee"/>')
        parts.append(f'<text x="{cx+(r+20)*math.cos(a):.1f}" '
                     f'y="{cy+(r+20)*math.sin(a):.1f}" text-anchor="middle" '
                     f'font-size="10" fill="#555">{html.escape(w)}</text>')
    for ti, tw in enumerate(topics):
        top6 = {w for w, _ in tw[:6]}
        vals = [1.0 if w in top6 else 0.0 for w in words]
        vals.append(vals[0])
        pts = " ".join(
            f"{cx + r*v*math.cos(-math.pi/2 + 2*math.pi*i/n):.1f},"
            f"{cy + r*v*math.sin(-math.pi/2 + 2*math.pi*i/n):.1f}"
            for i, v in enumerate(vals))
        parts.append(f'<polygon points="{pts}" fill="{COLORS[ti%len(COLORS)]}" '
                     f'fill-opacity="0.12" stroke="{COLORS[ti%len(COLORS)]}" stroke-width="2"/>')
        parts.append(f'<rect x="{30+ti*110}" y="600" width="10" height="10" '
                     f'fill="{COLORS[ti%len(COLORS)]}"/>')
        parts.append(f'<text x="{44+ti*110}" y="609" font-size="11" fill="#444">簇{ti+1}</text>')
    parts.append("</svg>")
    viz.write_text(path, "\n".join(parts))


def main() -> None:
    ap = argparse.ArgumentParser(description="4-A 主题聚类（离线轻量版）")
    ap.add_argument("--corpus", default="data/sample_poems.txt")
    ap.add_argument("--num-topics", type=int, default=5)
    ap.add_argument("--top-n", type=int, default=20)
    args = ap.parse_args()

    poems = load_poems(Path(args.corpus))
    docs = [tokenize(p["text"]) for p in poems]
    mat, vocab = tfidf_matrix(docs)
    if not vocab:
        raise SystemExit("词表为空，请检查语料")
    k = min(args.num_topics, len(poems))
    labels = cluster(mat, len(vocab), k)
    topics = topic_words(mat, vocab, labels, k, args.top_n)

    out = Path("output")
    viz.ensure_dir(out)
    viz.write_csv(out / "topic_words.csv",
                  ["cluster"] + [f"top{i}" for i in range(1, args.top_n + 1)],
                  [[f"簇{i+1}"] + [w for w, _ in tw] for i, tw in enumerate(topics)])
    members = defaultdict(list)
    for poem, lab in zip(poems, labels):
        members[lab].append(f"{poem['author']}《{poem['title']}》")
    viz.write_csv(out / "cluster_members.csv", ["cluster", "count", "poems"],
                  [[f"簇{i+1}", len(members[i]), "；".join(members[i])]
                   for i in range(k)])
    result = {"method": "TF-IDF + KMeans（非 LDA）", "num_topics": k,
              "poems": len(poems), "vocab": len(vocab),
              "topics": [{"id": i, "words": [w for w, _ in tw],
                          "members": members[i]} for i, tw in enumerate(topics)]}
    viz.write_text(out / "topic_clusters.json",
                   json.dumps(result, ensure_ascii=False, indent=2))
    svg_radar(out / "topic_radar.svg", topics)

    print(f"[load] {len(poems)} 首诗 / {len(vocab)} 个二字组特征（出现≥2次）")
    for i, tw in enumerate(topics):
        print(f"\n[簇 {i+1}] {len(members[i])} 首：{'；'.join(members[i][:5])}")
        print("  Top-10: " + "、".join(w for w, _ in tw[:10]))
    print("\n[out] output/topic_words.csv / cluster_members.csv / topic_clusters.json / topic_radar.svg")


if __name__ == "__main__":
    main()
