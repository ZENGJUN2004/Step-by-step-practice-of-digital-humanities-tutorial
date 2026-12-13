#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""综合项目《红楼梦数字人文全景档案》· 数据流编排器

把散落在 6 个章节练习里的"算法函数"抽出来，围绕同一份红楼梦语料依次调用，
让上游产出真正成为下游输入：

  语料 →[2-A 分词]→ tokens →[3-A 搭配]→ 宝玉语义场
       →[2-B 网络]→ 人物度数 →[6-A 布局]→ 人物关系图谱
       →[4-B 情感]→ 逐回情感曲线
  五步产物 →[12-A 展厅]→ 可逛的综合展厅

不复制粘贴任何算法：每个计算都调用对应练习的核心函数（importlib 动态载入
lite 模块），本脚本只负责准备数据、贯通数据流、统一输出与记录调用日志。

用法：python meta-hongloumeng/run_pipeline.py
依赖：Python 3.10+ 标准库；复用 common/viz.py。无第三方包、无网络。
"""
from __future__ import annotations

import html
import importlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = Path(__file__).resolve().parent
DATA = META / "data"
OUT = META / "output"
CORPUS = DATA / "corpus.txt"

# 依次把各章目录加入 sys.path，动态载入 lite 模块，复用其纯函数
for sub in ("common", "ch02-text-mining", "ch03-corpus", "ch04-literature",
            "ch06-philosophy", "ch12-metaverse"):
    sys.path.insert(0, str(ROOT / sub))

viz = importlib.import_module("viz")
m2a = importlib.import_module("2a_text_mining_lite")   # tokenize / split_chapters / tfidf_drift
m2b = importlib.import_module("2b_dialog_network")     # CHARS / DIALOGS（加权关系）
m3a = importlib.import_module("3a_collocation_lite")   # collocations（互信息）
m4b = importlib.import_module("4b_sentiment_lite")     # score_text（情感打分）
m6a = importlib.import_module("6a_knowledge_graph_lite")  # layout（力导向布局）
m12a = importlib.import_module("12a_virtual_gallery")  # build_html（展厅）

LOG: list[dict] = []


def log(step: str, tool: str, inp: str, out: list[str], note: str) -> None:
    LOG.append({"step": step, "tool": tool, "input": inp,
                "output": [str(Path(o).name) for o in out], "note": note})
    print(f"[{step}] {tool} ← {inp}")
    print(f"       → {', '.join(Path(o).name for o in out)}")


def step1_words(text: str) -> tuple[list[str], list[list[str]]]:
    """2-A：分词 + TF-IDF 漂移。返回 tokens 与分回文档，供后续步骤复用。"""
    chapters = m2a.split_chapters(text)
    docs = [m2a.tokenize(c) for c in chapters]
    tokens = [w for d in docs for w in d]
    counter = Counter(tokens)
    viz.write_csv(OUT / "word_top50.csv", ["word", "count"], counter.most_common(50))
    drift = m2a.tfidf_drift(docs, split=min(40, len(docs) // 2))
    viz.write_csv(OUT / "feature_drift.csv",
                  ["word", "first40", "last40", "drift"], drift)
    top20 = counter.most_common(20)
    viz.svg_bar(OUT / "word_freq.svg", "2-A · Top-20 高频词",
                [w for w, _ in top20], [c for _, c in top20], "词", "频次")
    up = [r for r in drift if r[3] > 0][:8]
    down = [r for r in drift if r[3] < 0][-8:]
    viz.svg_bar(OUT / "drift.svg", "2-A · 前后 40 回 TF-IDF 漂移",
                [r[0] for r in up + down], [r[3] for r in up + down],
                "词", "TF-IDF 差值")
    log("1", "2-A 文本挖掘", f"语料 {len(chapters)} 回 / {len(tokens)} token",
        [OUT / "word_top50.csv", OUT / "feature_drift.csv",
         OUT / "word_freq.svg", OUT / "drift.svg"],
        "复用 2a.tokenize / tfidf_drift；输出 tokens 供步骤 3 使用")
    return tokens, docs


def step2_network() -> tuple[list[tuple[str, int]], dict[str, int]]:
    """2-B：人物对话网络。复用其人物表与加权关系，算度数并排名。"""
    deg: Counter = Counter()
    for a, b, w in m2b.DIALOGS:
        deg[a] += w
        deg[b] += w
    top = sorted(deg.items(), key=lambda x: -x[1])[:10]
    viz.write_csv(OUT / "character_degree.csv", ["char", "weighted_degree"],
                  [[c, d] for c, d in top])

    # 圆环布局画网络（复用 viz.svg_network，与 2-B 离线回退同法）
    nodes = list(m2b.CHARS)
    import math
    pos = {n: (0.5 + 0.42 * math.cos(2 * math.pi * i / len(nodes)),
               0.5 + 0.42 * math.sin(2 * math.pi * i / len(nodes)))
           for i, n in enumerate(nodes)}
    vnodes = {n: (*pos[n], max(6, 4 + deg[n] / 20),
                  "#c0392b" if n in dict(top) else "#2980b9") for n in nodes}
    edges = [(a, b, w / 40) for a, b, w in m2b.DIALOGS]
    viz.svg_network(OUT / "dialog_network.svg", "2-B · 人物对话网络（节点大小=加权度数）",
                    vnodes, edges)
    log("2", "2-B 对话网络", f"2-B 人物表 {len(nodes)} 人 / 关系 {len(m2b.DIALOGS)} 条",
        [OUT / "character_degree.csv", OUT / "dialog_network.svg"],
        "复用 2b.CHARS / DIALOGS；Top-1 人物喂给步骤 3，度数喂给步骤 5")
    return top, dict(deg)


def step3_collocation(tokens: list[str], keyword: str) -> None:
    """3-A：搭配词。复用 collocations（互信息算法），输入换成 2-A 的分词结果。"""
    rows = m3a.collocations(tokens, keyword, 5)
    rows.sort(key=lambda r: -r["mi"])
    viz.write_csv(OUT / "collocation.csv",
                  ["collocate", "count", "avg_distance", "mi"],
                  [[r["collocate"], r["count"], r["avg_distance"], r["mi"]] for r in rows])
    t = rows[:12]
    viz.svg_bar(OUT / "collocation.svg", f"3-A · “{keyword}”的搭配词（互信息 Top-12）",
                [r["collocate"] for r in t], [r["mi"] for r in t], "搭配词", "MI")
    log("3", "3-A 搭配词", f"2-A tokens + 2-B 关键词“{keyword}”",
        [OUT / "collocation.csv", OUT / "collocation.svg"],
        "复用 3a.collocations；关键词由步骤 2 度数排名决定")


def step4_sentiment(text: str) -> None:
    """4-B：逐回情感曲线。复用 score_text，词典按红楼梦用词就地扩充。"""
    m4b.POSITIVE.update({
        "诗词", "流水", "宴饮", "春风", "琴声", "月光", "笑语", "亭台",
        "竹影", "花园", "海棠", "欢喜", "团圆", "叙旧",
    })
    m4b.NEGATIVE.update({
        "仕途", "官场", "抄检", "病因", "判案", "债银", "寒窗", "流放",
        "棺木", "遗稿", "荒园", "冷雨", "孤灯", "药方", "算盘", "契书",
    })
    chapters = m2a.split_chapters(text)
    rows = []
    for i, ch in enumerate(chapters, 1):
        s, pos, neg, ev = m4b.score_text(ch)
        rows.append([f"第{i}回", s, pos, neg, "；".join(ev[:8])])
    viz.write_csv(OUT / "sentiment.csv",
                  ["chapter", "score", "positive_hits", "negative_hits", "evidence"], rows)
    scores = [r[1] for r in rows]
    viz.svg_line(OUT / "sentiment_curve.svg", "4-B · 逐回情感曲线",
                 {"情感分数": (list(range(1, len(scores) + 1)), scores)},
                 "回目序号", "情感分数（0=负面，1=正面）", width=960, height=460)
    log("4", "4-B 情感曲线", f"语料 {len(chapters)} 回（词典按红楼梦用词扩充）",
        [OUT / "sentiment.csv", OUT / "sentiment_curve.svg"],
        "复用 4b.score_text；逐回切分复用 2a.split_chapters")


def step5_graph(top: list[tuple[str, int]], deg: dict[str, int]) -> None:
    """6-A：人物关系图谱。复用 layout 力导向布局，节点权重来自步骤 2。"""
    nodes = [{"id": n, "name": n, "type": "person", "label": "人物",
              "degree": deg.get(n, 0)} for n in m2b.CHARS]
    edges = [{"source": a, "target": b, "type": "dialog", "weight": w,
              "note": f"对话共现 {w} 次"} for a, b, w in m2b.DIALOGS]
    pos = m6a.layout(nodes, edges)
    W, H = 1000, 680
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'width="100%" style="max-width:{W}px;background:#111a2b;border-radius:8px">']
    parts.append(f'<text x="{W/2:.0f}" y="34" text-anchor="middle" font-size="18" '
                 f'font-weight="bold" fill="#e8eef7">5 · 红楼梦人物关系图谱（节点大小=对话度数）</text>')
    parts.append('<g id="edges">')
    for e in edges:
        x1, y1 = pos[e["source"]]
        x2, y2 = pos[e["target"]]
        parts.append(f'<line class="edge" data-from="{e["source"]}" data-to="{e["target"]}" '
                     f'x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                     f'stroke="#4ecdc4" stroke-width="1.4" opacity="0.4">'
                     f'<title>{html.escape(e["note"])}</title></line>')
    parts.append('</g><g id="nodes">')
    top_names = {c for c, _ in top}
    for d in nodes:
        x, y = pos[d["id"]]
        size = 7 + min(deg.get(d["id"], 0), 400) / 28
        color = "#ffd07f" if d["id"] in top_names else "#7fd4ff"
        label = html.escape(d["name"])
        parts.append(f'<g class="node" data-id="{d["id"]}" style="cursor:pointer">'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size:.1f}" fill="{color}" '
                     f'stroke="#fff" stroke-width="1.2"/>'
                     f'<text x="{x+size+5:.1f}" y="{y+4:.1f}" font-size="11" '
                     f'fill="#e8eef7">{label}</text></g>')
    parts.append("</g></svg>")
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>红楼梦人物关系图谱 · 综合项目</title><style>
body{{font-family:"Microsoft YaHei",sans-serif;margin:2em auto;max-width:1080px;padding:0 1em;background:#0d1424;color:#e8eef7}}
#detail{{margin-top:1em;padding:1em;border-left:4px solid #7fd4ff;background:#15203a;min-height:2.6em;font-size:14px}}
small{{color:#9fb0c9}}</style></head><body>
<h1>红楼梦人物关系图谱</h1>
<p><small>布局算法复用 6-A 力导向函数；节点权重来自 2-B 对话度数 · 点击节点高亮邻居</small></p>
{''.join(parts)}
<div id="detail">点击节点高亮它的对话邻居。</div>
<script>
var sel=null;
document.querySelectorAll('.node').forEach(function(g){{g.addEventListener('click',function(e){{
  if(e.detail>1)return;var id=this.dataset.id;sel=(sel===id)?null:id;var nb=new Set();
  if(sel)document.querySelectorAll('.edge').forEach(function(l){{
    if(l.dataset.from===sel||l.dataset.to===sel){{nb.add(l.dataset.from);nb.add(l.dataset.to)}}}});
  document.querySelectorAll('.node').forEach(function(n){{n.style.opacity=(!sel||nb.has(n.dataset.id))?'1':'0.18'}});
  document.querySelectorAll('.edge').forEach(function(l){{l.setAttribute('opacity',(!sel||l.dataset.from===sel||l.dataset.to===sel)?'0.9':'0.06')}});
  document.getElementById('detail').textContent=sel?('人物：'+sel+'　对话度数 '+
    document.querySelectorAll('.edge[data-from="'+sel+'"],.edge[data-to="'+sel+'"]').length):'点击节点高亮邻居。';
}})}});
</script></body></html>"""
    viz.write_text(OUT / "character_graph.html", page)
    viz.write_csv(OUT / "character_degrees_full.csv", ["char", "weighted_degree"],
                  [[n, deg.get(n, 0)] for n in sorted(m2b.CHARS, key=lambda x: -deg.get(x, 0))])
    log("5", "6-A 知识图谱", f"2-B 人物关系 {len(edges)} 条 + 度数权重",
        [OUT / "character_graph.html", OUT / "character_degrees_full.csv"],
        "复用 6a.layout 力导向布局；节点权重来自步骤 2")


def step6_gallery(top: list[tuple[str, int]]) -> None:
    """12-A：把前五步产物包装成展品，复用 build_html 生成综合展厅。"""
    c1 = top[0][0] if top else "宝玉"
    exhibits = [
        {"id": "w", "title": "词频地形", "era": "2-A 文本挖掘", "color": "#c0392b",
         "desc": "对 80 回语料分词后统计高频词，并用 TF-IDF 比较前后 40 回的用词漂移。词表与漂移图见步骤 1 产物。"},
        {"id": "n", "title": "人物网络", "era": "2-B 对话网络", "color": "#2980b9",
         "desc": f"以人物对话共现构建加权网络，度数最高的是 {c1}（{top[0][1] if top else 0}）。节点越大代表对话越多。"},
        {"id": "c", "title": f"“{c1}”语义场", "era": "3-A 搭配词", "color": "#8e44ad",
         "desc": f"把步骤 2 选出的核心人物“{c1}”作为关键词，在步骤 1 的分词结果上统计窗口共现，按互信息排序得到搭配词语义场。"},
        {"id": "s", "title": "情感起伏", "era": "4-B 情感曲线", "color": "#27ae60",
         "desc": "逐回情感打分绘成曲线。词典按红楼梦用词扩充，分数仅用于同一作品内部的回目比较。"},
        {"id": "g", "title": "关系图谱", "era": "6-A 知识图谱", "color": "#d35400",
         "desc": "复用 6-A 力导向布局，把人物关系排布成可点击的图谱；节点大小沿用步骤 2 的对话度数。"},
    ]
    viz.write_text(META / "data" / "exhibits.json",
                   json.dumps(exhibits, ensure_ascii=False, indent=2))
    viz.write_text(OUT / "final_gallery.html", m12a.build_html(exhibits, "《红楼梦》数字人文全景展厅"))
    log("6", "12-A 虚拟展厅", "前五步产物 → 5 件展品",
        [OUT / "final_gallery.html", META / "data" / "exhibits.json"],
        "复用 12a.build_html；把综合项目打包成可逛的展厅")


def main() -> None:
    if not CORPUS.exists():
        raise SystemExit(f"语料不存在：{CORPUS}")
    OUT.mkdir(parents=True, exist_ok=True)
    text = CORPUS.read_text(encoding="utf-8")

    tokens, _docs = step1_words(text)
    top, deg = step2_network()
    step3_collocation(tokens, top[0][0])
    step4_sentiment(text)
    step5_graph(top, deg)
    step6_gallery(top)

    viz.write_text(OUT / "pipeline_log.json",
                   json.dumps(LOG, ensure_ascii=False, indent=2))
    metrics = {
        "chapters": len(m2a.split_chapters(text)),
        "tokens": len(tokens),
        "word_types": len(set(tokens)),
        "characters": len(m2b.CHARS),
        "relations": len(m2b.DIALOGS),
        "top_character": top[0][0],
        "top_degree": top[0][1],
        "top5": [[c, d] for c, d in top[:5]],
        "steps": len(LOG),
    }
    viz.write_text(OUT / "metrics.json", json.dumps(metrics, ensure_ascii=False, indent=2))
    print(f"\n[done] {len(LOG)} 步调用链完成，产物 {len(list(OUT.iterdir()))} 个文件 -> {OUT}")
    print(f"[metrics] {json.dumps(metrics, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
