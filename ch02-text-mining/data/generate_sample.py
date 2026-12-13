#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 2-A 用的模拟语料（非《红楼梦》原文）。

用途：在无网络、无原文授权的环境下验证分词—词频—TF-IDF 漂移全流程。
前 40 回与后 40 回使用不同词库，便于观察词汇漂移。
运行：python data/generate_sample.py
"""
from pathlib import Path

EARLY = ["花园", "诗词", "宴饮", "海棠", "流水", "春风", "琴声", "月光", "笑语", "亭台",
         "竹影", "丫鬟", "绣帘", "香炉", "茶盏"]
LATE = ["仕途", "官场", "家道", "抄检", "病因", "判案", "田庄", "债银", "寒窗",
        "流放", "棺木", "遗稿", "旧仆", "荒园", "冷雨", "孤灯", "药方", "算盘", "契书"]
COMMON = ["贾宝玉", "林黛玉", "薛宝钗", "王熙凤", "贾母", "史湘云", "袭人", "晴雯", "紫鹃",
          "贾政", "贾琏", "探春", "迎春", "惜春", "妙玉", "刘姥姥", "府中", "院里", "说道", "只见"]


def chapter_text(i: int) -> str:
    pool = EARLY if i <= 40 else LATE
    lines = [f"第{i}回"]
    for j in range(6):
        a, b, c, d = pool[(i + j) % len(pool)], COMMON[(i * 2 + j) % len(COMMON)], \
            pool[(i + j + 3) % len(pool)], COMMON[(i * 3 + j) % len(COMMON)]
        lines.append(f"{b}说道，{a}与{c}皆是院里常事，{d}只见府中人事往复。")
        lines.append(f"这一日{c}随{d}至亭边，{a}犹在，{b}因数日前旧话提起{c}，众人无言。")
    return "\n".join(lines)


def main() -> None:
    out = Path(__file__).parent / "hongloumeng_sample.txt"
    out.write_text("\n\n".join(chapter_text(i) for i in range(1, 81)), encoding="utf-8")
    print(f"[sample] 80 回模拟语料 -> {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
