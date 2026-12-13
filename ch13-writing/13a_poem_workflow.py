#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 13-A：AI 诗歌创作的工作流记录工具（零依赖）。

不调用 LLM：读取已保存的初稿与人工修改稿，逐行比对，
生成对照表与 HTML 展示页，把"AI 提供素材、人类做判断"的过程留痕。

用法：python 13a_poem_workflow.py
产出：output/poem_comparison.csv、output/poem_comparison.html
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402


def poem_lines(path: str) -> list[str]:
    text = Path(path).read_text(encoding="utf-8")
    # 只取标题后的正文行，跳过表格与空行
    lines = []
    started = False
    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("# "):
            started = True
            continue
        if not started or not s or s.startswith("|") or s.startswith("##"):
            continue
        lines.append(s)
    return lines


def main() -> None:
    draft = poem_lines("data/poem_draft.md")
    final = poem_lines("data/poem_final.md")
    n = min(len(draft), len(final))
    rows = [[i + 1, draft[i], final[i], "改" if draft[i] != final[i] else "留"]
            for i in range(n)]
    if len(draft) > n:
        rows += [[i + 1, d, "", "删"] for i, d in enumerate(draft[n:], n)]
    if len(final) > n:
        rows += [[i + 1, "", f, "增"] for i, f in enumerate(final[n:], n)]
    viz.write_csv("output/poem_comparison.csv", ["行号", "AI初稿", "人工定稿", "状态"], rows)

    changed = sum(1 for r in rows if r[3] != "留")
    prompt = Path("data/prompt_13a.md").read_text(encoding="utf-8")
    prompt_steps = len(re.findall(r"^## ", prompt, flags=re.M))
    trs = "\n".join(
        f"<tr><td>{r[0]}</td><td>{html.escape(r[1])}</td><td>{html.escape(r[2])}</td>"
        f"<td>{'<b>' + r[3] + '</b>' if r[3] != '留' else r[3]}</td></tr>" for r in rows)
    page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>AI 诗歌修改对照 · 第 13 章</title>
<style>
body {{ font-family:"Microsoft YaHei",sans-serif; background:#f7f5f0; color:#333; padding:28px; }}
h1 {{ font-size:22px; }} .meta {{ color:#777; font-size:13px; margin-bottom:18px; }}
table {{ border-collapse:collapse; width:100%; background:#fff; }}
th,td {{ border:1px solid #ddd; padding:9px 12px; text-align:left; font-size:14px; }}
th {{ background:#ece7dc; }} tr:nth-child(even) td {{ background:#fbfaf7; }}
</style></head><body>
<h1>《绿色练习》：AI 初稿与人工定稿对照</h1>
<p class="meta">初稿 {len(draft)} 行 · 定稿 {len(final)} 行 · 改动 {changed} 行 · 提示词步骤 {prompt_steps} 步</p>
<table><tr><th>行号</th><th>AI 初稿</th><th>人工定稿</th><th>状态</th></tr>{trs}</table>
</body></html>
"""
    viz.write_text("output/poem_comparison.html", page)
    print(f"[poem] 初稿 {len(draft)} 行 / 定稿 {len(final)} 行 / 改动 {changed} 行")
    print(f"[out] output/poem_comparison.csv / poem_comparison.html")


if __name__ == "__main__":
    main()
