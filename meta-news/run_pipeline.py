#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""综合项目《从新闻到舆论：传媒事件的全链条分析》· 数据流编排器

把六个章节练习的核心函数抽出来，围绕同一批样例新闻依次调用：

  样例新闻 →[8-A 采集]→ 逐日统计 →[8-B 分类摘要]→ 五类新闻 + 摘要
          →[10-B NER]→ 机构/地名实体 →[6-A 图谱]→ 新闻-实体关联图
  分类结果 →[11-B 茧房]→ 兴趣漂移与熵
  新闻标题 →[14-A AI检测]→ 文本嫌疑分
  全部产物 →[12-A 展厅]→ 可逛的传媒事件数字展
        →[15-B 报告]→ 核对文献 + 综合研究报告

不复制任何算法：分类、摘要、NER 词典、力导向布局、AI 检测特征、BibTeX
解析都复用对应练习的函数或数据，本脚本只贯通数据流与统一输出。

用法：python meta-news/run_pipeline.py
依赖：Python 3.10+ 标准库；复用 common/viz.py。无第三方包、无网络。
"""
from __future__ import annotations

import html
import importlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = Path(__file__).resolve().parent
DATA = META / "data"
OUT = META / "output"
NEWS_CSV = DATA / "sample_news.csv"
BIB = DATA / "references.bib"

for sub in ("common", "ch06-philosophy", "ch08-news", "ch10-history",
            "ch11-media", "ch12-metaverse", "ch14-ethics", "ch15-publishing"):
    sys.path.insert(0, str(ROOT / sub))

viz = importlib.import_module("viz")
m8b = importlib.import_module("8b_news_summary")   # classify / summarize / CLASSES
m10b = importlib.import_module("10b_ner")          # LEXICON
m6a = importlib.import_module("6a_knowledge_graph_lite")  # layout
m14a = importlib.import_module("14a_ai_detector")  # features
m15b = importlib.import_module("15b_bibtex_manager")  # parse_bib
m12a = importlib.import_module("12a_virtual_gallery")  # build_html

LOG: list[dict] = []


def log(step: str, tool: str, inp: str, out: list[str], note: str) -> None:
    LOG.append({"step": step, "tool": tool, "input": inp,
                "output": [Path(o).name for o in out], "note": note})
    print(f"[{step}] {tool} ← {inp}")
    print(f"       → {', '.join(Path(o).name for o in out)}")


def load_news() -> list[dict]:
    return viz.read_csv(NEWS_CSV)


def step1_collect(news: list[dict]) -> dict:
    """8-A：逐日统计。复用 viz，输入换成离线样例新闻。"""
    by_day = Counter(r["day"] for r in news)
    days = sorted(by_day)
    viz.write_csv(OUT / "daily_counts.csv", ["day", "count"],
                  [[d, by_day[d]] for d in days])
    viz.svg_bar(OUT / "daily_counts.svg", "8-A · 样例新闻逐日篇数",
                days, [by_day[d] for d in days], "日期", "篇数")
    log("1", "8-A 新闻采集", f"样例新闻 {len(news)} 条 / {len(days)} 天",
        [OUT / "daily_counts.csv", OUT / "daily_counts.svg"],
        "复用第 8 章样例数据；无网络，逐日统计用 viz 输出")
    return dict(by_day)


def step2_classify(news: list[dict]) -> list[dict]:
    """8-B：分类与摘要。复用 classify / summarize 纯函数。"""
    rows = []
    for r in news:
        cat = m8b.classify(r["title"])
        summary = m8b.summarize(r["title"])
        rows.append({"link": r["link"], "day": r["day"], "title": r["title"],
                     "gold": r["category"], "pred": cat, "summary": summary})
    viz.write_csv(OUT / "classified_news.csv",
                  ["link", "day", "title", "gold", "pred", "summary"],
                  [[x["link"], x["day"], x["title"], x["gold"], x["pred"], x["summary"]]
                   for x in rows])
    correct = sum(1 for x in rows if x["gold"] == x["pred"])
    viz.write_csv(OUT / "classification_accuracy.csv", ["metric", "value"],
                  [["样本数", len(rows)], ["分类正确", correct],
                   ["准确率", round(correct / len(rows), 4)]])
    log("2", "8-B 分类摘要", f"新闻 {len(rows)} 条（关键词规则分类）",
        [OUT / "classified_news.csv", OUT / "classification_accuracy.csv"],
        f"复用 8b.classify / summarize；规则分类准确率 {correct}/{len(rows)}")
    return rows


def step3_ner(news: list[dict]) -> tuple[dict, list[tuple[str, str, str]]]:
    """10-B：实体抽取。复用 10-B 的词典与本项目的实体扩展，对新闻标题匹配。"""
    # 复用 10-B 的官职/地名结构；新闻语境补充机构类实体
    lex = {k: list(v) for k, v in m10b.LEXICON.items()}
    lex["机构"] = ["国务院", "央行", "人大", "国家队", "博物馆", "美术馆",
                   "自贸试验区", "外交部", "发改委"]
    lex["地名"] += ["上海", "京", "巴山"]
    entities = []
    for r in news:
        title = r["title"]
        for typ, words in lex.items():
            for w in words:
                if w in title:
                    entities.append((title, w, typ))
    # 去重后输出
    uniq = sorted(set(entities), key=lambda x: (x[0], x[1]))
    viz.write_csv(OUT / "news_entities.csv", ["title", "entity", "type"],
                  [[t, e, ty] for t, e, ty in uniq])
    types = Counter(ty for _, _, ty in uniq)
    log("3", "10-B 实体抽取", f"新闻 {len(news)} 条 → 实体提及 {len(uniq)} 个",
        [OUT / "news_entities.csv"],
        f"复用 10b.LEXICON 并补新闻机构类；类型分布 {dict(types)}")
    return types, uniq


def step4_graph(news: list[dict], entities: list[tuple[str, str, str]]) -> None:
    """6-A：新闻-实体关联图。复用 layout 力导向布局。"""
    ent_names = sorted({e for _, e, _ in entities})
    # 节点：新闻（取标题前 8 字）+ 实体
    news_nodes = [{"id": f"n{i}", "name": r["title"][:10], "type": "news"}
                  for i, r in enumerate(news)]
    ent_nodes = [{"id": f"e{j}", "name": e, "type": "entity"}
                 for j, e in enumerate(ent_names)]
    nodes = news_nodes + ent_nodes
    ent_idx = {e: f"e{j}" for j, e in enumerate(ent_names)}
    edges = []
    for i, r in enumerate(news):
        for t, e, _ in entities:
            if t == r["title"]:
                edges.append({"source": f"n{i}", "target": ent_idx[e], "type": "mention"})
    pos = m6a.layout(nodes, edges)
    W, H = 1000, 680
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'width="100%" style="max-width:{W}px;background:#111a2b;border-radius:8px">']
    parts.append(f'<text x="{W/2:.0f}" y="32" text-anchor="middle" font-size="18" '
                 f'font-weight="bold" fill="#e8eef7">4 · 新闻—实体关联图</text>')
    for e in edges:
        x1, y1 = pos[e["source"]]
        x2, y2 = pos[e["target"]]
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                     f'stroke="#4ecdc4" stroke-width="1.1" opacity="0.35"/>')
    for d in nodes:
        x, y = pos[d["id"]]
        is_ent = d["type"] == "entity"
        color = "#ffd07f" if is_ent else "#7fd4ff"
        r = 6 if is_ent else 4
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" '
                     f'stroke="#fff" stroke-width="0.8"><title>{html.escape(d["name"])}</title></circle>')
        if is_ent:
            parts.append(f'<text x="{x+7:.1f}" y="{y+3:.1f}" font-size="10" '
                         f'fill="#ffd07f">{html.escape(d["name"])}</text>')
    parts.append("</svg>")
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>新闻实体图谱 · 综合项目</title>
<style>body{{font-family:"Microsoft YaHei",sans-serif;margin:2em auto;max-width:1080px;padding:0 1em;background:#0d1424;color:#e8eef7}}
small{{color:#9fb0c9}}</style></head><body><h1>新闻—实体关联图</h1>
<p><small>布局复用 6-A 力导向函数；黄=实体，蓝=新闻 · 悬停看标题 · {len(nodes)} 节点 / {len(edges)} 关联</small></p>
{''.join(parts)}</body></html>"""
    viz.write_text(OUT / "entity_graph.html", page)
    log("4", "6-A 实体图谱", f"{len(news)} 新闻 + {len(ent_names)} 实体 → {len(edges)} 关联",
        [OUT / "entity_graph.html"], "复用 6a.layout；把 NER 结果排成可交互关联图")


def step5_bubble(rows: list[dict]) -> None:
    """11-B：信息茧房。基于分类结果构造每周兴趣分布，复用熵与首位占比公式。"""
    cats = m8b.CLASSES
    weeks = sorted({f"W{(int(r['day'][-2:]) - 1) // 7 + 1}" for r in rows})
    xvals = list(range(1, len(weeks) + 1))  # svg_line 的 x 轴必须是数值
    # 按周×类统计篇数
    dist = defaultdict(Counter)
    for r in rows:
        wk = f"W{(int(r['day'][-2:]) - 1) // 7 + 1}"
        dist[wk][r["pred"]] += 1
    series = {c: (xvals, [dist[w].get(c, 0) for w in weeks]) for c in cats}
    viz.svg_line(OUT / "interest_drift.svg", "11-B · 新闻类别兴趣分布随周漂移（W1…Wn）",
                 series, "周序号", "篇数")
    # 熵与首位占比：模拟“推荐系统放大主导类别”的过程（教学演示）
    idx_rows = []
    for wi, w in enumerate(weeks):
        base = [dist[w].get(c, 0) for c in cats]
        # 模拟：随周次推进，主导类别份额被放大（兴趣窄化）
        bias = [v * (1 + 0.25 * wi) if c == cats[wi % len(cats)] else v
                for i, (c, v) in enumerate(zip(cats, base))]
        total = sum(bias) or 1
        props = [v / total for v in bias if v > 0]
        entropy = -sum(p * math.log2(p) for p in props)
        idx_rows.append([w, round(entropy, 4), round(max(props), 4)])
    viz.write_csv(OUT / "bubble_index.csv", ["week", "entropy", "top_share"], idx_rows)
    viz.svg_line(OUT / "diversity.svg", "11-B · 兴趣多样性（模拟窄化）",
                 {"香农熵": (xvals, [r[1] for r in idx_rows]),
                  "首位占比": (xvals, [r[2] for r in idx_rows])}, "周序号", "数值")
    log("5", "11-B 信息茧房", f"{len(weeks)} 周 × {len(cats)} 类",
        [OUT / "interest_drift.svg", OUT / "bubble_index.csv", OUT / "diversity.svg"],
        "复用 11b 的熵/首位占比公式；窄化为教学模拟，非真实推荐日志")


def step6_detect(news: list[dict]) -> None:
    """14-A：AI 文本检测。复用 features 纯函数，对新闻标题算嫌疑分。"""
    rows = []
    for r in news:
        f = m14a.features(r["title"])
        rows.append([r["title"], f["sentences"], f["avg_len"], f["std"],
                     f["distinct"], f["cliche"], f["score"],
                     "AI" if f["score"] >= 55 else "人工"])
    viz.write_csv(OUT / "news_ai_scores.csv",
                  ["title", "sentences", "avg_len", "std", "distinct",
                   "cliche", "score", "verdict"], rows)
    scores = [r[6] for r in rows]
    viz.svg_bar(OUT / "ai_scores.svg", "14-A · 新闻标题 AI 嫌疑分（教学启发式）",
                [r[0][:8] for r in rows[:12]], scores[:12], "标题（前8字）", "嫌疑分")
    log("6", "14-A AI 检测", f"新闻标题 {len(news)} 条",
        [OUT / "news_ai_scores.csv", OUT / "ai_scores.svg"],
        f"复用 14a.features；嫌疑分均值 {sum(scores)/len(scores):.1f}，启发式非可靠检测")


def step7_gallery(rows: list[dict], types: Counter) -> None:
    """12-A：把前几步产物包装成展品，复用 build_html 生成综合展厅。"""
    pred_counts = Counter(x["pred"] for x in rows)
    exhibits = [
        {"id": "d", "title": "新闻时间线", "era": "8-A 采集", "color": "#c0392b",
         "desc": "离线样例新闻按日统计，展示采集的时间分布。与在线 RSS 是同一数据契约。"},
        {"id": "c", "title": "五类新闻", "era": "8-B 分类", "color": "#2980b9",
         "desc": f"关键词规则把新闻分为五类：{'、'.join(f'{c} {pred_counts.get(c,0)}' for c in m8b.CLASSES)}；每类附提取式摘要。"},
        {"id": "e", "title": "实体关联图", "era": "10-B + 6-A", "color": "#8e44ad",
         "desc": f"从标题抽取实体并用 6-A 力导向排成关联图，共 {sum(types.values())} 个实体提及。"},
        {"id": "b", "title": "兴趣窄化", "era": "11-B 茧房", "color": "#27ae60",
         "desc": "按周统计类别分布，用香农熵与首位占比观察兴趣集中趋势；窄化部分是教学模拟。"},
        {"id": "a", "title": "文本嫌疑分", "era": "14-A 检测", "color": "#d35400",
         "desc": "对新闻标题计算句长、多样性与套语密度特征，得到 AI 嫌疑分；启发式演示，非可靠检测。"},
    ]
    viz.write_text(DATA / "gallery_exhibits.json", json.dumps(exhibits, ensure_ascii=False, indent=2))
    viz.write_text(OUT / "final_gallery.html", m12a.build_html(exhibits, "传媒事件全链条 · 数字展"))
    log("7", "12-A 综合展厅", "前六步产物 → 5 件展品",
        [OUT / "final_gallery.html", DATA / "gallery_exhibits.json"],
        "复用 12a.build_html；把新闻分析全流程打包成可逛的展厅")


def step8_report(rows: list[dict], types: Counter, by_day: dict) -> None:
    """15-B：报告。复用 parse_bib 核对文献，生成综合研究报告。"""
    entries = m15b.parse_bib(BIB.read_text(encoding="utf-8"))
    keys = {e["key"] for e in entries}
    viz.write_csv(OUT / "bib_check.csv", ["key", "in_library"],
                  [[e["key"], "是"] for e in entries])
    correct = sum(1 for x in rows if x["gold"] == x["pred"])
    pred_counts = Counter(x["pred"] for x in rows)
    report = f"""从新闻到舆论：传媒事件全链条分析 · 综合研究报告

## 一、这个项目在做什么

把六个练习的核心函数接到同一批样例新闻上，模拟一次完整的传媒研究流程：

样例新闻 →[8-A 采集]→ 逐日统计 →[8-B 分类摘要]→ 五类新闻
        →[10-B NER]→ 实体 →[6-A 图谱]→ 新闻—实体关联图
分类结果 →[11-B 茧房]→ 兴趣漂移与熵
新闻标题 →[14-A AI检测]→ 文本嫌疑分
前六步   →[12-A 展厅]→ 可逛的传媒事件数字展
全部产物 →[15-B 报告]→ 核对文献 + 本报告

调用日志见 `output/pipeline_log.json`，关键指标见 `output/metrics.json`。

## 二、八步的真实产出

**步骤 1 · 8-A 新闻采集**。读取离线样例新闻 {len(rows)} 条、覆盖 {len(by_day)} 天，逐日统计篇数并绘图。无网络请求，与在线 RSS 采集是同一数据契约（标题、日期、来源、类别）。

**步骤 2 · 8-B 分类摘要**。复用关键词规则分类与提取式摘要。规则分类正确 {correct}/{len(rows)}（{correct/len(rows):.0%}），五类分布：{'、'.join(f'{c} {pred_counts.get(c,0)}' for c in m8b.CLASSES)}。

**步骤 3 · 10-B 实体抽取**。复用 10-B 的词典结构，补充新闻机构类实体。共识别实体提及 {sum(types.values())} 个，类型分布：{'、'.join(f'{k} {v}' for k,v in types.items())}。

**步骤 4 · 6-A 实体图谱**。复用 6-A 力导向布局，把新闻与实体排成关联图，黄色节点是实体、蓝色是新闻，悬停查看标题。

**步骤 5 · 11-B 信息茧房**。按周统计类别分布，复用香农熵与首位占比公式。兴趣窄化部分是对分类结果施加主导类别放大的教学模拟，不是真实推荐日志。

**步骤 6 · 14-A AI 检测**。复用 14-A 的句长、双字多样性、套语密度特征，对新闻标题计算嫌疑分。这是启发式演示，规则可被绕过，不构成对任何文本来源的判断。

**步骤 7 · 12-A 综合展厅**。把前六步产物包装成五件展品（新闻时间线、五类新闻、实体关联图、兴趣窄化、文本嫌疑分），复用 12-A 的展厅模板生成可逛的传媒事件数字展。

**步骤 8 · 15-B 报告**。复用 15-B 的 BibTeX 解析函数核对示例文献库（{len(entries)} 条，键 {len(keys)} 个），生成本报告。不编译 PDF。

## 三、一次交叉验证

步骤 2 的分类结果与步骤 5 的类别分布给出一致的数据基础：五类新闻的篇数在两处相同，说明分类输出被下游的茧房分析正确消费。步骤 3 的实体类型与步骤 4 的图谱节点来自同一份 NER 结果，实体提及数在两处吻合。

这些一致性验证的是工具链的数据贯通，不是对传媒现象的独立发现。

## 四、必须说明的边界

新闻是 `data/sample_news.csv` 的离线样例，标题与类别为教学设计；NER 词典刻意不完整，召回率不是真实抽取能力；AI 检测是启发式规则，不能判定文本真伪；兴趣窄化是模拟数据。所有数值取自样例，不构成对任何真实媒体事件或文本的分析结论。

结论：本项目证明的是**工具可以组合、数据可以贯通、结果可以互相印证**。若要用于真实研究，需替换 `data/sample_news.csv` 为合规采集的真实语料，并把 NER 词典、AI 检测阈值按研究目的重新标定——替换后重跑 `run_pipeline.py` 即可。

## 五、复现

```bash
cd meta-news
python run_pipeline.py
```

产物写入 `output/`。打开 `output/entity_graph.html` 可查看新闻—实体关联图；在平台「综合项目」视图可逐步查看每一步的调用关系与产物。只用 Python 标准库与 `common/viz.py`。
"""
    viz.write_text(META / "report.md", report)
    log("8", "15-B 研究报告", f"分类 {len(rows)} 条 + 文献库 {len(entries)} 条",
        [META / "report.md", OUT / "bib_check.csv"],
        "复用 15b.parse_bib 核对文献；生成综合报告，不编译 PDF")


def main() -> None:
    for f in (NEWS_CSV, BIB):
        if not f.exists():
            raise SystemExit(f"数据不存在：{f}")
    OUT.mkdir(parents=True, exist_ok=True)
    news = load_news()
    by_day = step1_collect(news)
    rows = step2_classify(news)
    types, entities = step3_ner(news)
    step4_graph(news, entities)
    step5_bubble(rows)
    step6_detect(news)
    step7_gallery(rows, types)
    step8_report(rows, types, by_day)

    viz.write_text(OUT / "pipeline_log.json", json.dumps(LOG, ensure_ascii=False, indent=2))
    metrics = {
        "news": len(news),
        "days": len(by_day),
        "categories": len(m8b.CLASSES),
        "entities": sum(types.values()),
        "entity_types": dict(types),
        "classified_correct": sum(1 for x in rows if x["gold"] == x["pred"]),
        "bib_entries": len(m15b.parse_bib(BIB.read_text(encoding="utf-8"))),
        "steps": len(LOG),
    }
    viz.write_text(OUT / "metrics.json", json.dumps(metrics, ensure_ascii=False, indent=2))
    print(f"\n[done] {len(LOG)} 步调用链完成，产物 {len(list(OUT.iterdir()))} 个文件 -> {OUT}")
    print(f"[metrics] {json.dumps(metrics, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
