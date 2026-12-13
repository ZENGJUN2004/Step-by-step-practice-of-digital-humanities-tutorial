#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 13-B：世界观与小说章节对照工具（零依赖）。

不调用 LLM：读取世界观设定与改写后的第一章，按预设要素检索章节中的
落地证据，生成对照表。关键词命中只是形式检查，不评价文学质量。

用法：python 13b_worldbuilding.py
产出：output/worldview_coverage.csv、output/worldview_coverage.html
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402

ELEMENTS = {
    "地理": ["岚屿", "纸禁区", "巷子", "影子馆"],
    "历史": ["焚档令", "archive", "三年前"],
    "规则": ["读痕", "忘掉", "记忆", "一张纸"],
    "冲突": ["未寄", "代价", "委托", "名字"],
}


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？])", text)
    return [s.strip() for s in parts if s.strip()]


def main() -> None:
    world = Path("data/worldview_draft.md").read_text(encoding="utf-8")
    chapter = Path("data/novel_chapter1.md").read_text(encoding="utf-8")
    chapter_body = "\n".join(l for l in chapter.splitlines() if not l.startswith("# "))
    sents = sentences(chapter_body)

    rows = []
    for element, words in ELEMENTS.items():
        for w in words:
            hits = [s for s in sents if w in s]
            rows.append([element, w, len(hits), hits[0][:60] if hits else "（未出现）"])
    viz.write_csv("output/worldview_coverage.csv",
                  ["要素", "关键词", "命中次数", "示例句"], rows)

    world_chars = len(re.findall(r"[\u4e00-\u9fa5]", world))
    chap_chars = len(re.findall(r"[\u4e00-\u9fa5]", chapter_body))
    trs = "\n".join(
        f"<tr><td>{html.escape(str(r[0]))}</td><td>{html.escape(str(r[1]))}</td>"
        f"<td>{r[2]}</td><td>{html.escape(str(r[3]))}</td></tr>" for r in rows)
    page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>世界观落地对照 · 第 13 章</title>
<style>
body {{ font-family:"Microsoft YaHei",sans-serif; background:#f5f3ef; color:#333; padding:28px; }}
h1 {{ font-size:22px; }} .meta {{ color:#777; font-size:13px; }}
table {{ border-collapse:collapse; width:100%; background:#fff; }}
th,td {{ border:1px solid #ddd; padding:8px 10px; text-align:left; font-size:13px; }}
th {{ background:#e8e3d9; }}
</style></head><body>
<h1>《潮痕》世界观要素在第一章中的落地检查</h1>
<p class="meta">世界观设定 {world_chars} 汉字 · 第一章 {chap_chars} 汉字 · 检索为形式检查，不替代文学评价</p>
<table><tr><th>要素</th><th>关键词</th><th>命中次数</th><th>示例句</th></tr>{trs}</table>
</body></html>
"""
    viz.write_text("output/worldview_coverage.html", page)
    print(f"[text] 世界观 {world_chars} 汉字 / 第一章 {chap_chars} 汉字")
    for element in ELEMENTS:
        total = sum(r[2] for r in rows if r[0] == element)
        print(f"[coverage] {element}: {total} 次命中")
    print("[out] output/worldview_coverage.csv / worldview_coverage.html")


if __name__ == "__main__":
    main()
