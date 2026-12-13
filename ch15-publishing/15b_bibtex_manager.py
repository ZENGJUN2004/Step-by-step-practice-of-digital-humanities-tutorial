#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 15-B：BibTeX 文献库管理（零依赖）。

解析 .bib 条目、统计类型与年份、输出文献清单 HTML，
并核对正文中的 cite 键是否都有对应条目。

用法：python 15b_bibtex_manager.py
产出：output/bibliography.html、output/bib_stats.csv、
      output/citation_check.csv
"""
from __future__ import annotations

import html
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402


def field(block: str, name: str) -> str:
    m = re.search(rf"{name}\s*=\s*\{{([^}}]*)\}}", block)
    return m.group(1).strip() if m else ""


def parse_bib(text: str) -> list[dict]:
    entries = []
    for m in re.finditer(r"@(\w+)\{([^,]+),([\s\S]*?)\n\}", text):
        typ, key, block = m.group(1), m.group(2).strip(), m.group(3)
        entries.append({"type": typ, "key": key,
                        "author": field(block, "author"),
                        "title": field(block, "title"),
                        "year": field(block, "year"),
                        "venue": field(block, "publisher") or field(block, "journal")})
    return entries


def main() -> None:
    bib = Path("data/references.bib").read_text(encoding="utf-8")
    tex = Path("data/essay.tex").read_text(encoding="utf-8")
    entries = parse_bib(bib)
    by_type = Counter(e["type"] for e in entries)
    by_year = Counter(e["year"] for e in entries if e["year"])

    viz.write_csv("output/bib_stats.csv", ["dimension", "value", "count"],
                  [["条目总数", "all", len(entries)]] +
                  [["类型", k, v] for k, v in sorted(by_type.items())] +
                  [["年份", k, v] for k, v in sorted(by_year.items())])

    cites = [k.strip() for g in re.findall(r"\\cite\{([^}]+)\}", tex) for k in g.split(",")]
    keys = {e["key"] for e in entries}
    viz.write_csv("output/citation_check.csv", ["cite_key", "in_bib", "in_text"],
                  [[k, "是" if k in keys else "否", "是"] for k in sorted(set(cites))] +
                  [[k, "是", "否"] for k in sorted(keys - set(cites))])

    lis = "\n".join(
        f"<li><b>{html.escape(e['title'])}</b><br>"
        f"<span>{html.escape(e['author'])} · {html.escape(e['venue'])} · {html.escape(e['year'])}</span><br>"
        f"<code>{html.escape(e['key'])}</code></li>" for e in entries)
    viz.write_text("output/bibliography.html", f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>文献清单 · 第 15 章</title>
<style>
body {{ font-family:"Microsoft YaHei",sans-serif; max-width:820px; margin:36px auto; padding:0 20px; }}
h1 {{ font-size:22px; }} li {{ margin-bottom:14px; line-height:1.6; }}
span {{ color:#666; font-size:13px; }} code {{ color:#a33; font-size:12px; }}
</style></head><body>
<h1>示例文献库（{len(entries)} 条）</h1>
<p style="color:#777;font-size:13px">教学示例条目，正式引用前须在 Zotero 中核对完整元数据与开放获取状态。</p>
<ol>{lis}</ol></body></html>
""")
    print(f"[bib] {len(entries)} 条 / 类型 {dict(by_type)} / 年份 {dict(by_year)}")
    print(f"[cite] 正文引用 {len(set(cites))} 个键；未定义 {sorted(set(cites)-keys) or '无'}")
    print("[out] output/bibliography.html / bib_stats.csv / citation_check.csv")


if __name__ == "__main__":
    main()
