#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 3-B：依存句法树可视化（离线规则版）。

原版依赖 spaCy + zh_core_web_sm，本版用规则近似标注主谓宾、定中、状中关系，
输出内嵌 SVG 的 HTML（无需联网）与边表 CSV。

注意：这是教学用规则近似，不是统计模型的句法分析结果；真实研究请用 spaCy /
HanLP 等模型，并人工校订。

用法：python 3b_dependency_tree.py
"""
from __future__ import annotations

import csv
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz

WORDS = """
曲曲折折 的 荷塘 上面 弥望着 田田 叶子 水藻 真 绿 把 终年 贮蓄 绿色 全
拿出来 了 这个 人 也许 永远 不 回来 明天 就 秋夜 雨 落在 青石板 路上 发出
细碎 声响 站在 屋檐 下 看着 雨丝 织成 一张 网 出 很 高 像 舞女 裙 水 出
""".split()
MAX_LEN = max(len(w) for w in WORDS)
VERBS = {"弥望着", "绿", "拿出来", "回来", "落在", "发出", "站在", "看着", "织成", "像", "是"}
NOUNS = {"荷塘", "上面", "田田", "叶子", "水藻", "终年", "绿色", "人", "明天",
         "秋夜", "雨", "青石板", "路上", "声响", "屋檐", "下", "雨丝", "一张", "网",
         "水", "高", "舞女", "裙", "曲曲折折", "田田"}
ADVS = {"真", "全", "也许", "永远", "不", "就"}
FUNCS = {"的", "把", "了"}
PUNCT = {"，", "。", "！", "？", "；", "："}


def tokenize(sentence: str) -> list[str]:
    out = []
    for seg in re.findall(r"[\u4e00-\u9fff]+|，|。|！|？", sentence):
        if seg in PUNCT:
            out.append(seg)
            continue
        i = 0
        while i < len(seg):
            for n in range(min(MAX_LEN, len(seg) - i), 0, -1):
                w = seg[i:i + n]
                if w in WORDS:
                    out.append(w)
                    i += n
                    break
            else:
                out.append(seg[i])
                i += 1
    return out


def pos_of(w: str) -> str:
    if w in PUNCT:
        return "punct"
    if w in VERBS:
        return "VERB"
    if w in ADVS:
        return "ADV"
    if w in FUNCS:
        return "PART"
    if w in NOUNS:
        return "NOUN"
    return "OTHER"


def parse(tokens: list[str]) -> list[tuple[str, str, str]]:
    """返回 [(head, dep, relation)]，head/None 表示根节点。"""
    edges: list[tuple[str, str, str]] = []
    # 实词序列（去标点、去虚词）用于定位中心
    content = [i for i, t in enumerate(tokens) if t not in PUNCT and t not in FUNCS]
    if not content:
        return edges

    # 根：取最靠后的动词，否则取最后的实词
    root_candidates = [i for i in content if tokens[i] in VERBS]
    root = root_candidates[-1] if root_candidates else content[-1]
    edges.append(("ROOT", tokens[root], "root"))

    def link(head: str | None, dep: str, rel: str) -> None:
        if head and head != dep:
            edges.append((head, dep, rel))

    for i, t in enumerate(tokens):
        if t in PUNCT or i == root:
            continue
        p = pos_of(t)
        # 左右最近的实词中心（不跨标点）
        right = next((j for j in content if j > i and
                      not any(tokens[k] in PUNCT for k in range(i + 1, j))), None)
        left = next((j for j in reversed(content[:i]) if
                     not any(tokens[k] in PUNCT for k in range(j + 1, i))), None)

        if p == "PART":
            link(tokens[right] if right is not None else tokens[root], t,
                 "case" if t == "把" else "mark")
        elif p == "ADV":
            link(tokens[right] if right is not None else tokens[root], t, "advmod")
        elif t in VERBS:
            link(tokens[root], t, "dep")
        elif t in NOUNS:
            if left is not None and tokens[left] in VERBS:
                link(tokens[left], t, "obj")
            elif right is not None and tokens[right] in VERBS:
                link(tokens[right], t, "nsubj")
            elif left is not None:
                link(tokens[left], t, "amod")
            else:
                link(tokens[root], t, "obl")
        else:
            link(tokens[right] if right is not None else tokens[root], t, "amod")

    for t in dict.fromkeys(tokens):
        if t in PUNCT:
            link(tokens[root], t, "punct")
    return edges


def load_sentences(path: Path) -> list[str]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or re.match(r"^\d+\.", s) or "《" in s or "：" in s:
            continue
        for part in re.split(r"(?<=[。！？])", s):
            if part.strip():
                out.append(part.strip())
    return out


def render(tokens: list[str], edges: list[tuple[str, str, str]]) -> str:
    """水平依存树 SVG：词在下，弧线在上。"""
    n = len(tokens)
    slot = 92
    w = max(720, n * slot + 80)
    h = 250
    y_word = 175
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
             f'viewBox="0 0 {w} {h}" font-family="Microsoft YaHei, SimHei, sans-serif">',
             '<rect width="100%" height="100%" fill="#ffffff"/>',
             f'<text x="{w/2:.0f}" y="26" text-anchor="middle" font-size="14" '
             f'fill="#2c3e50">依存树（规则近似标注）</text>']

    pos_x = {i: 40 + i * slot for i in range(n)}
    # 先画弧线，交替高度避免重叠
    for k, (head, dep, rel) in enumerate(edges):
        if head == "ROOT":
            continue
        try:
            hi = tokens.index(head)
            di = tokens.index(dep)
        except ValueError:
            continue
        x1, x2 = pos_x[hi] + 28, pos_x[di] + 28
        top = 78 - (k % 3) * 22
        d = f"M {x1} {y_word-8} Q {(x1+x2)/2:.1f} {top} {x2} {y_word-8}"
        parts.append(f'<path d="{d}" fill="none" stroke="#2980b9" stroke-width="1.4"/>')
        parts.append(f'<text x="{(x1+x2)/2:.1f}" y="{top-4}" text-anchor="middle" '
                     f'font-size="10" fill="#2980b9">{html.escape(rel)}</text>')

    for i, t in enumerate(tokens):
        x = pos_x[i]
        parts.append(f'<rect x="{x}" y="{y_word}" width="56" height="34" rx="4" '
                     f'fill="#ecf5fb" stroke="#2980b9"/>')
        parts.append(f'<text x="{x+28}" y="{y_word+22}" text-anchor="middle" '
                     f'font-size="13" fill="#2c3e50">{html.escape(t)}</text>')
        parts.append(f'<text x="{x+28}" y="{y_word+50}" text-anchor="middle" '
                     f'font-size="9" fill="#7f8c8d">{pos_of(t)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    sentences = load_sentences(Path("data/sample_sentence.txt"))
    if not sentences:
        sentences = ["曲曲折折的荷塘上面，弥望着田田的叶子。",
                     "这个人，也许永远不回来，也许明天就回来。"]

    out = Path("output")
    viz.ensure_dir(out)
    all_edges = []
    sections = []
    for idx, s in enumerate(sentences, 1):
        tokens = tokenize(s)
        edges = parse(tokens)
        all_edges.extend([[idx, h, d, r] for h, d, r in edges])
        sections.append(f"<h2>句 {idx}：{html.escape(s)}</h2>{render(tokens, edges)}")
        print(f"[parse] 句{idx}: {' / '.join(tokens)}")
        print("  " + "; ".join(f"{h}→{d}({r})" for h, d, r in edges))

    viz.write_csv(out / "dependency_edges.csv",
                  ["sentence", "head", "dep", "relation"], all_edges)
    page = """<!DOCTYPE html><html><head><meta charset="utf-8">
<title>依存句法树 · 练习 3-B</title>
<style>body{font-family:"Microsoft YaHei",sans-serif;max-width:1100px;margin:2em auto;padding:0 1em}
h1{color:#2c3e50}h2{font-size:16px;margin-top:1.6em}
.block{overflow-x:auto;border:1px solid #e5e5e5;border-radius:8px;padding:1em;margin-bottom:1.5em}
.note{color:#7f8c8d;font-size:13px}</style></head><body>
<h1>依存句法树 · 练习 3-B</h1>
<p class="note">规则近似标注（非 spaCy 模型输出）。弧线上为依存关系，词下方为粗粒度词性。</p>
"""
    for sec in sections:
        page += f'<div class="block">{sec}</div>\n'
    page += "</body></html>"
    viz.write_text(out / "dep_tree.html", page)
    print(f"[out] output/dep_tree.html, output/dependency_edges.csv（{len(all_edges)} 条边）")


if __name__ == "__main__":
    main()
