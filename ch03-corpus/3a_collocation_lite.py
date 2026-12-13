#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 3-A：搭配词统计（离线轻量版）。

原版 3a_collocation.py 依赖 jieba + matplotlib。本版改用内置轻量词典做
正向最大匹配分词，并用 common/viz.py 输出 SVG 图表，零第三方依赖可运行。

用法：
    python 3a_collocation_lite.py --keyword 雨 --window 5
    python 3a_collocation_lite.py --keyword 故乡 --corpus data/sample_corpus.txt
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz

# 覆盖样例语料的常用词表；真实研究建议换成 jieba 等通用分词器。
DICT_WORDS = """
秋夜 的 雨 落在 青石板 路上 发出 细碎 声响 老槐树 在 风中 摇晃 枝叶 滴 着 水
像 是 要 把 整个 夏天 故事 都 讲完 站 屋檐 下 看 织成 一张 网 网住 远处 灯火
也 近处 归心 城市 显得 温柔 霓虹灯 晕开 一片 打翻 颜料 行人 撑 伞 脚步 匆忙
没有 人 停 下来 只有 街角 猫 蹲 纸盒 眯 眼 任凭 打湿 它 毛 记忆 故乡 也是 这样
母亲 门口 手里 拿 一把 旧 伞面 上 还 留 前年 泥点 她 喊 回家 吃饭 声音 穿过
清晰 得 耳边 那时候 落下 带 稻香 泥土 气息 如今 住 高楼 玻璃窗 变 沉闷 楼下
车流 喇叭 永远 不会 停歇 喧嚣 偶尔 深夜 醒来 听 空调 外机 忽然 想起 老屋
那些 被 浸透 木梁 月光 窗棂 清晨 停了 天边 云 裂开 一道 缝 露出 深蓝 夜空
星星 一颗 暗处 点亮 小灯 空气 味道 混合 青草 清香 深吸 一口气 心里 什么
东西 洗涤 干净 透明 原来 不只 天空 写给 大地 情书 每一滴 句子 连起来 就是
篇 关于 生长 文章 种子 发芽 河流 雨后 涨满 万物 湿润 舒展 筋骨 准备 迎接
新 阳光 收起 走进 脚下 积水 反光 倒映 走 得慢 任由 肩头 发顶 裸露 皮肤 凉意
沁入 一句 告诉 你 这场 一部分 和 而 但 又 就 才 并 从 到 对 与 及 等
"""
LEXICON = set(DICT_WORDS.split())
MAX_LEN = max(len(w) for w in LEXICON)


def tokenize(text: str) -> list[str]:
    """正向最大匹配 + 单字回退，只保留汉字。"""
    out: list[str] = []
    for seg in re.findall(r"[\u4e00-\u9fff]+", text):
        i = 0
        while i < len(seg):
            for n in range(min(MAX_LEN, len(seg) - i), 0, -1):
                word = seg[i:i + n]
                if word in LEXICON:
                    out.append(word)
                    i += n
                    break
            else:
                out.append(seg[i])
                i += 1
    return out


def collocations(tokens: list[str], keyword: str, window: int) -> list[dict]:
    """左右 ±window 词窗口内统计共现，并算简化互信息 MI。"""
    positions = [i for i, t in enumerate(tokens) if t == keyword]
    co: Counter = Counter()
    dist_sum: dict[str, int] = {}
    for pos in positions:
        for off in range(-window, window + 1):
            j = pos + off
            if off == 0 or not (0 <= j < len(tokens)):
                continue
            w = tokens[j]
            if w == keyword:
                continue
            co[w] += 1
            dist_sum[w] = dist_sum.get(w, 0) + abs(off)

    total, nk = len(tokens), len(positions)
    # 共现机会基数：每个关键词位置有左右各 window 个窗口位置
    n_windows = nk * 2 * window
    rows = []
    for w, c in co.most_common():
        nw = tokens.count(w)
        px, py = nk / total, nw / total
        pxy = c / n_windows if n_windows else 0.0
        mi = math.log2(pxy / (px * py)) if pxy > 0 and px > 0 and py > 0 else 0.0
        rows.append({"collocate": w, "count": c,
                     "avg_distance": round(dist_sum[w] / c, 2),
                     "mi": round(mi, 4)})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description="3-A 搭配词统计（离线轻量版）")
    ap.add_argument("--keyword", default="雨")
    ap.add_argument("--window", type=int, default=5)
    ap.add_argument("--corpus", default="data/sample_corpus.txt")
    args = ap.parse_args()

    text = Path(args.corpus).read_text(encoding="utf-8")
    tokens = tokenize(text)
    rows = collocations(tokens, args.keyword, args.window)
    rows.sort(key=lambda r: -r["mi"])

    out = Path("output")
    viz.write_csv(out / f"collocations_{args.keyword}.csv",
                  ["collocate", "count", "avg_distance", "mi"],
                  [[r["collocate"], r["count"], r["avg_distance"], r["mi"]] for r in rows])
    top = rows[:15]
    viz.svg_bar(out / f"collocations_{args.keyword}_count.svg",
                f"“{args.keyword}”的搭配词（共现次数 Top-15）",
                [r["collocate"] for r in top], [r["count"] for r in top],
                "搭配词", "共现次数", width=820)
    viz.svg_bar(out / f"collocations_{args.keyword}_mi.svg",
                f"“{args.keyword}”的搭配词（互信息 Top-15）",
                [r["collocate"] for r in top], [r["mi"] for r in top],
                "搭配词", "MI", width=820)

    print(f"[load] {len(tokens)} tokens（轻量词典分词，窗口 ±{args.window}）")
    print(f"[keyword] {args.keyword}: {tokens.count(args.keyword)} 次 / 搭配词 {len(rows)} 个")
    print("[Top-10 by MI]")
    for r in rows[:10]:
        print(f"  {r['collocate']:<6s} 共现 {r['count']:>2d}  "
              f"距离 {r['avg_distance']:.2f}  MI {r['mi']}")


if __name__ == "__main__":
    main()
