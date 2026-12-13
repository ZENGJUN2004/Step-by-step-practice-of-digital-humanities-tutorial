#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 15-A：LaTeX 文档结构检查与预览（零依赖）。

不编译 PDF（需要 TeX 发行版）；检查 .tex 必备结构、引用完整性，
并生成一份 HTML 预览，便于在无 LaTeX 环境下查看正文。

用法：python 15a_latex_check.py
产出：output/latex_checklist.md、output/essay_preview.html
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402


def main() -> None:
    tex = Path("data/essay.tex").read_text(encoding="utf-8")
    bib = Path("data/references.bib").read_text(encoding="utf-8")
    bibkeys = set(re.findall(r"@\w+\{([^,]+),", bib))
    cites = [k.strip() for g in re.findall(r"\\cite\{([^}]+)\}", tex) for k in g.split(",")]
    missing = sorted(set(cites) - bibkeys)

    checks = [
        ("文档类声明", r"\documentclass" in tex),
        ("中文宏包 ctex", "ctex" in tex),
        ("document 环境开始", r"\begin{document}" in tex),
        ("document 环境结束", r"\end{document}" in tex),
        ("章节命令", r"\section" in tex),
        ("参考文献命令", r"\bibliography" in tex),
        ("所有 cite 键均已定义", not missing),
    ]
    lines = ["# LaTeX 文档检查清单", "",
             f"- 源文件：`data/essay.tex`（{len(tex)} 字符）",
             f"- 引用命令：{len(cites)} 处，涉及 {len(set(cites))} 个键",
             f"- 文献库：{len(bibkeys)} 条", ""]
    for name, ok in checks:
        lines.append(f"- {'[通过]' if ok else '[未通过]'} {name}")
    if missing:
        lines += ["", "## 未定义的引用键", ""] + [f"- {k}" for k in missing]
    lines += ["", "## 说明", "",
              "本检查只验证文本结构与引用键，不编译 PDF。完整排版请用 Overleaf 或本地 TeX 发行版。", ""]
    viz.write_text("output/latex_checklist.md", "\n".join(lines))

    m = re.search(r"\\begin\{verse\}([\s\S]*?)\\end\{verse\}", tex)
    poem = [l.strip().rstrip("\\").strip() for l in m.group(1).splitlines() if l.strip()] if m else []
    poem_html = "<br>".join(html.escape(l) for l in poem)
    viz.write_text("output/essay_preview.html", f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>LaTeX 文稿预览 · 第 15 章</title>
<style>
body {{ font-family:"Microsoft YaHei",sans-serif; max-width:760px; margin:40px auto;
       padding:0 24px; line-height:1.9; color:#222; }}
h1 {{ font-size:24px; border-bottom:2px solid #ddd; padding-bottom:10px; }}
h2 {{ font-size:18px; margin-top:28px; }}
.poem {{ background:#f7f7f4; padding:18px 24px; border-left:4px solid #999; }}
.note {{ color:#777; font-size:13px; }}
</style></head><body>
<h1>《绿色练习》：AI 辅助诗歌创作中的人机协作</h1>
<p class="note">这是 LaTeX 文稿的 HTML 预览，不是 PDF 编译结果。</p>
<h2>引言</h2>
<p>在生成式人工智能环境中，诗歌写作的人机分工逐渐成为可观察的创作过程。本文以一首十二行短诗为例，记录从模型初稿到人工定稿的修改路径。</p>
<h2>诗作定稿</h2>
<div class="poem">{poem_html}</div>
<h2>修改说明</h2>
<p>初稿由语言模型生成，人工修改五处：替换拟人套语、加入具体年份、强化动词、把抽象设问改为具体事件、以口语打断抒情。</p>
<h2>结语</h2>
<p>五处修改的共同点，是把可替换的句子换成只有这首诗才需要的句子。</p>
</body></html>
""")
    print(f"[check] {sum(1 for _, ok in checks if ok)}/{len(checks)} 项通过；未定义引用 {missing or '无'}")
    print("[out] output/latex_checklist.md / essay_preview.html")


if __name__ == "__main__":
    main()
