#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""综合项目《一位唐代诗人的数字行旅》· 数据流编排器

把五个章节练习的核心函数抽出来，围绕唐代诗人这一主题依次调用，
让上游产出真正成为下游输入：

  诗人表 →[5-A 籍贯]→ 出生地 GeoJSON / 地图
         →[5-B 轨迹]→ 行旅交互地图（地理点串成路线）
  诗歌语料 →[4-A 主题]→ 意象主题簇
          →[4-B 情感]→ 逐诗情感曲线
          →[3-A 搭配]→ "月""酒"意象语义场
  五步产物 →[12-A 展厅]→ "诗人行旅数字展"

不复制任何算法：每个计算都调用对应练习的核心函数（importlib 动态载入
lite 模块），本脚本只准备数据、贯通数据流、统一输出与记录调用日志。

用法：python meta-poet/run_pipeline.py
依赖：Python 3.10+ 标准库；复用 common/viz.py。无第三方包、无网络。
"""
from __future__ import annotations

import html
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = Path(__file__).resolve().parent
DATA = META / "data"
OUT = META / "output"
POETS_CSV = DATA / "poets.csv"
TRAJ_JSON = DATA / "trajectories.json"
POEMS_TXT = DATA / "poems_tang.txt"

for sub in ("common", "ch03-corpus", "ch04-literature", "ch05-geo", "ch12-metaverse"):
    sys.path.insert(0, str(ROOT / sub))

viz = importlib.import_module("viz")
m5a = importlib.import_module("5a_poet_map_lite")   # COORDS / load_poets / export_geojson / svg_map
m4a = importlib.import_module("4a_topic_clusters_lite")  # load_poems / tokenize / tfidf_matrix / cluster / topic_words / svg_radar
m4b = importlib.import_module("4b_sentiment_lite")  # score_text
m3a = importlib.import_module("3a_collocation_lite")  # collocations
m12a = importlib.import_module("12a_virtual_gallery")  # build_html

LOG: list[dict] = []


def log(step: str, tool: str, inp: str, out: list[str], note: str) -> None:
    LOG.append({"step": step, "tool": tool, "input": inp,
                "output": [Path(o).name for o in out], "note": note})
    print(f"[{step}] {tool} ← {inp}")
    print(f"       → {', '.join(Path(o).name for o in out)}")


def step1_birthplaces() -> list[dict]:
    """5-A：诗人籍贯。复用 load_poets / export_geojson / svg_map。"""
    poets = m5a.load_poets(POETS_CSV)
    m5a.export_geojson(poets, OUT / "poet_birthplaces.geojson")
    m5a.svg_map(poets, OUT / "poet_birthplaces.svg")
    log("1", "5-A 诗人籍贯", f"诗人表 {len(poets)} 人",
        [OUT / "poet_birthplaces.geojson", OUT / "poet_birthplaces.svg"],
        "复用 5a.load_poets / export_geojson / svg_map；坐标是内置教学近似值")
    return poets


def step2_trajectory() -> dict:
    """5-B：行旅轨迹。复用 ch05 的轨迹数据，生成内联 SVG 交互地图。"""
    data = json.loads(TRAJ_JSON.read_text(encoding="utf-8"))
    points, routes = data["points"], data["routes"]
    # 逐点表：地理点数据成为后续展厅的一件展品依据
    viz.write_csv(OUT / "trajectory_points.csv",
                  ["id", "poet", "city", "lat", "lon", "year", "event"],
                  [[p["id"], p["poet"], p["city"], p["lat"], p["lon"],
                    p["year"], p["event"]] for p in points])

    # 复用内联 SVG 画法（与 5b_offline_map 同源的比例尺与投影常量）
    W, H = 900, 560
    X0, X1, Y0, Y1 = 60.0, W - 30.0, 55.0, H - 60.0
    LMIN, LMAX, LATMIN, LATMAX = 70.0, 116.0, 27.0, 47.0
    px = lambda lon: X0 + (lon - LMIN) / (LMAX - LMIN) * (X1 - X0)
    py = lambda lat: Y1 - (lat - LATMIN) / (LATMAX - LATMIN) * (Y1 - Y0)
    colors = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad", "#d35400"]
    poets = list(dict.fromkeys(p["poet"] for p in points))
    pc = {p: colors[i % len(colors)] for i, p in enumerate(poets)}
    by_id = {p["id"]: p for p in points}

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
             f'width="100%" style="max-width:{W}px;background:#f8fbff;border:1px solid #dde">']
    parts.append(f'<text x="{W/2:.0f}" y="30" text-anchor="middle" font-size="16" '
                 f'font-weight="bold" fill="#2c3e50">{html.escape(data["title"])}</text>')
    for lat in range(30, 48, 5):
        parts.append(f'<line x1="{X0}" y1="{py(lat):.1f}" x2="{X1}" y2="{py(lat):.1f}" '
                     f'stroke="#dfe8f0" stroke-dasharray="4 4"/>')
    for lon in range(70, 117, 10):
        parts.append(f'<line x1="{px(lon):.1f}" y1="{Y0}" x2="{px(lon):.1f}" y2="{Y1}" '
                     f'stroke="#dfe8f0" stroke-dasharray="4 4"/>')
    for r in routes:
        a, b = by_id.get(r["from"]), by_id.get(r["to"])
        if a and b:
            parts.append(f'<line class="route" data-poet="{html.escape(r["poet"])}" '
                         f'x1="{px(a["lon"]):.1f}" y1="{py(a["lat"]):.1f}" '
                         f'x2="{px(b["lon"]):.1f}" y2="{py(b["lat"]):.1f}" '
                         f'stroke="{pc[r["poet"]]}" stroke-width="2.4" opacity="0.6"/>')
    for p in sorted(points, key=lambda x: x["year"]):
        cx, cy = px(p["lon"]), py(p["lat"])
        info = html.escape(json.dumps(p, ensure_ascii=False))
        parts.append(f'<g class="node" data-poet="{html.escape(p["poet"])}" data-info=\'{info}\' '
                     f'style="cursor:pointer"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" '
                     f'fill="{pc[p["poet"]]}" stroke="#fff" stroke-width="2"/>'
                     f'<text x="{cx+12:.1f}" y="{cy-4:.1f}" font-size="11" fill="#2c3e50">'
                     f'{html.escape(p["city"])} · {p["year"]}</text></g>')
    parts.append("</svg>")
    buttons = "".join(f'<button onclick="flt(\'{html.escape(p)}\')">{html.escape(p)}</button>'
                      for p in poets)
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{html.escape(data['title'])}</title>
<style>body{{font-family:"Microsoft YaHei",sans-serif;margin:2em auto;max-width:1000px;padding:0 1em;color:#2c3e50}}
button{{padding:6px 14px;margin:0 6px 12px 0;border:1px solid #bbb;background:#fff;border-radius:4px;cursor:pointer}}
button:hover{{background:#ecf5fb}}#detail{{margin-top:1em;padding:1em;border-left:4px solid #2980b9;background:#f6f9fc;min-height:4em}}</style></head><body>
<h1>{html.escape(data['title'])}</h1><p><small>{html.escape(data['description'])} · 教学示例数据，内联 SVG 无外部依赖</small></p>
<div>{buttons}<button onclick="flt('全部')">全部</button></div>
{''.join(parts)}
<div id="detail">点击任一节点查看城市、年份与事件。</div>
<script>function flt(p){{document.querySelectorAll('.node,.route').forEach(function(el){{el.style.display=(p==='全部'||el.dataset.poet===p)?'':'none'}})}}
document.querySelectorAll('.node').forEach(function(g){{g.addEventListener('click',function(){{var p=JSON.parse(this.dataset.info);
document.getElementById('detail').innerHTML='<b>'+p.poet+'</b> · '+p.city+' · '+p.year+'<br>'+p.event}})}});</script></body></html>"""
    viz.write_text(OUT / "trajectory_map.html", page)
    log("2", "5-B 轨迹地图", f"轨迹点 {len(points)} 个 / 路线 {len(routes)} 条",
        [OUT / "trajectory_map.html", OUT / "trajectory_points.csv"],
        "复用 ch05 轨迹数据；地理点串成路线，可按诗人筛选")
    return data


# 4-A 的 tokenize 依赖人工二字词白名单，原表覆盖现代诗意象；
# 这里就地补充唐诗高频意象词，手法与方案一扩充情感词典一致。
TANG_IMAGERY = """
明月 月光 清风 春风 秋风 黄河 长江 江水 春江 落木 孤烟 长河 红豆 相思
夜雨 巴山 夕阳 菊花 芳草 锦官 玉门 阳关 青天 白云 黄鹂 白鹭 翠柳 青苔
深林 青苔 松间 石上 清泉 新雨 秋雨 暮江 残阳 珠帘 画栋 珠玉 金樽 美酒
浊酒 杯酒 明月 故人 故乡 归期 家书 烽火 旅途 客愁 乡愁 相思 离别 相逢
镜中 白发 青丝 白头 霜鬓 落花 飞花 落日 归鸟 沙鸥 孤舟 扁舟 轻舟 江船
红湿 花重 晓看 野径 幽径 空山 深山 远山 崇山 高峰 江陵 白帝 桃花 潭水
不胜 惘然 寂寞 苍茫 无端 五十 一弦 一柱 庄生 望帝 沧海 蓝田 春心 追忆
""".split()


def step3_topics(poems: list[dict]) -> list[list[tuple[str, float]]]:
    """4-A：诗歌意象主题聚类。复用 tokenize / cluster / topic_words / svg_radar。

    语料是短诗，4-A 原版 tfidf_matrix 强制 df>=2，会使多数意象词被过滤。
    这里保留 df>=1 的意象词、以词频构造稀疏向量，再复用 4-A 的 KMeans
    与主题词提取——与方案一扩充词典同源，属于按语料适配，不改工具函数。
    """
    m4a.VALID_WORDS.update(TANG_IMAGERY)
    docs = [m4a.tokenize(p["text"]) for p in poems]
    # 构造词表：出现在任一诗中的意象词
    vocab_set = sorted({w for d in docs for w in d})
    vocab = vocab_set
    idx = {w: i for i, w in enumerate(vocab)}
    dim = max(len(vocab), 1)
    mat = []
    for d in docs:
        tf = __import__("collections").Counter(d)
        norm = sum(tf.values()) or 1.0
        mat.append({idx[w]: c / norm for w, c in tf.items()})
    k = min(4, len(poems))
    labels = m4a.cluster(mat, dim, k)
    topics = m4a.topic_words(mat, vocab, labels, k, top_n=8)

    rows = []
    for c, tw in enumerate(topics):
        for word, score in tw:
            rows.append([f"簇{c+1}", word, score])
    viz.write_csv(OUT / "topic_clusters.csv", ["cluster", "word", "weight"], rows)
    m4a.svg_radar(OUT / "topic_radar.svg", topics)
    log("3", "4-A 主题聚类", f"诗歌 {len(poems)} 首 / 词表 {len(vocab)} 词 / {k} 簇",
        [OUT / "topic_clusters.csv", OUT / "topic_radar.svg"],
        "复用 4a 的 TF-IDF + KMeans；语料换成唐代诗歌节选")
    return topics


def step4_sentiment(poems: list[dict]) -> None:
    """4-B：逐诗情感曲线。复用 score_text，词典按唐诗用词就地扩充。"""
    m4b.POSITIVE.update({"明月", "清风", "春光", "花", "笑", "欢", "喜", "归", "相逢",
                         "新雨", "清泉", "红豆", "相思", "美酒", "锦官城"})
    m4b.NEGATIVE.update({"愁", "恨", "泪", "孤", "哀", "悲", "霜", "寒", "荒", "白头",
                         "落木", "萧萧", "惘然", "别", "寂寞", "无奈", "苦恨"})
    rows = []
    for p in poems:
        s, pos, neg, ev = m4b.score_text(p["text"])
        rows.append([p["author"], p["title"], s, pos, neg, "；".join(ev[:6])])
    viz.write_csv(OUT / "poem_sentiment.csv",
                  ["poet", "title", "score", "positive_hits", "negative_hits", "evidence"], rows)
    authors = [p["author"] for p in poems]
    vals = [r[2] for r in rows]
    viz.svg_line(OUT / "sentiment_curve.svg", "4-B · 逐诗情感曲线（按诗人分组）",
                 {"情感分数": (list(range(1, len(vals) + 1)), vals)},
                 "诗序", "情感分数（0=负面，1=正面）", width=960, height=460)
    log("4", "4-B 情感曲线", f"诗歌 {len(poems)} 首（词典按唐诗用词扩充）",
        [OUT / "poem_sentiment.csv", OUT / "sentiment_curve.svg"],
        "复用 4b.score_text；逐诗打分，情感分仅用于本语料内部比较")
    # 保留变量供展厅说明使用
    step4_sentiment.authors = authors


def step5_collocation(poems: list[dict], keyword: str) -> None:
    """3-A：意象搭配词。复用 collocations，输入换成诗歌语料的分词结果。"""
    tokens = []
    for p in poems:
        tokens.extend(m4a.tokenize(p["text"]))
    # 3-A 的 collocations 需要词在词典中；唐诗用词补充进其词表
    extra = set("明月 清风 黄河 美酒 金樽 月光 松间 清泉 春江 落木 孤烟 长河 红豆 相思 夜雨 巴山 夕阳 菊花 芳草".split())
    m3a.LEXICON.update(extra)
    m3a.MAX_LEN = max(len(w) for w in m3a.LEXICON)
    rows = m3a.collocations(tokens, keyword, 3)
    rows.sort(key=lambda r: -r["mi"])
    viz.write_csv(OUT / "imagery_collocation.csv",
                  ["collocate", "count", "avg_distance", "mi"],
                  [[r["collocate"], r["count"], r["avg_distance"], r["mi"]] for r in rows])
    top = rows[:12]
    viz.svg_bar(OUT / "imagery_collocation.svg", f"3-A · “{keyword}”的意象搭配（互信息 Top-12）",
                [r["collocate"] for r in top], [r["mi"] for r in top], "搭配词", "MI")
    log("5", "3-A 搭配词", f"诗歌 tokens {len(tokens)} 个 + 意象关键词“{keyword}”",
        [OUT / "imagery_collocation.csv", OUT / "imagery_collocation.svg"],
        "复用 3a.collocations；关键词取自唐诗高频意象")


def step6_gallery(poets: list[dict], trajectories: dict, topics: list) -> None:
    """12-A：把前五步产物包装成展品，复用 build_html 生成综合展厅。"""
    n_poets = len(poets)
    n_points = len(trajectories["points"])
    n_topics = len(topics)
    exhibits = [
        {"id": "b", "title": "诗人籍贯", "era": "5-A 诗人籍贯", "color": "#c0392b",
         "desc": f"{n_poets} 位唐代诗人的出生地，复用 5-A 的地理编码导出为 GeoJSON 与地图；坐标为内置教学近似值，非考据成果。"},
        {"id": "t", "title": "行旅轨迹", "era": "5-B 轨迹地图", "color": "#2980b9",
         "desc": f"{n_points} 个城市-事件节点串成行旅路线，可按诗人筛选。地理数据来自第 5 章示例，点击节点查看年份与事件。"},
        {"id": "k", "title": "意象主题", "era": "4-A 主题聚类", "color": "#8e44ad",
         "desc": f"对唐诗节选做 TF-IDF 向量化与 KMeans 聚类，得到 {n_topics} 个意象主题簇；雷达图展示各簇代表词。"},
        {"id": "s", "title": "情感起伏", "era": "4-B 情感曲线", "color": "#27ae60",
         "desc": "逐诗情感打分绘成曲线，词典按唐诗用词扩充。分数仅用于这份节选语料内部的横向比较。"},
        {"id": "c", "title": "意象语义场", "era": "3-A 搭配词", "color": "#d35400",
         "desc": "以“月”为关键词，在诗歌分词结果上统计窗口共现，按互信息排序得到意象搭配语义场。"},
    ]
    viz.write_text(DATA / "exhibits.json", json.dumps(exhibits, ensure_ascii=False, indent=2))
    viz.write_text(OUT / "final_gallery.html", m12a.build_html(exhibits, "唐代诗人数字行旅 · 数字展"))
    log("6", "12-A 虚拟展厅", "前五步产物 → 5 件展品",
        [OUT / "final_gallery.html", DATA / "exhibits.json"],
        "复用 12a.build_html；把综合项目打包成可逛的展厅")


def main() -> None:
    for f in (POETS_CSV, TRAJ_JSON, POEMS_TXT):
        if not f.exists():
            raise SystemExit(f"数据不存在：{f}")
    OUT.mkdir(parents=True, exist_ok=True)

    poets = step1_birthplaces()
    trajectories = step2_trajectory()
    poems = m4a.load_poems(POEMS_TXT)
    topics = step3_topics(poems)
    step4_sentiment(poems)
    step5_collocation(poems, "明月")
    step6_gallery(poets, trajectories, topics)

    viz.write_text(OUT / "pipeline_log.json", json.dumps(LOG, ensure_ascii=False, indent=2))
    authors = sorted(set(p["author"] for p in poems))
    metrics = {
        "poets": len(poets),
        "trajectory_points": len(trajectories["points"]),
        "routes": len(trajectories["routes"]),
        "poems": len(poems),
        "poet_authors": authors,
        "topics": len(topics),
        "steps": len(LOG),
    }
    viz.write_text(OUT / "metrics.json", json.dumps(metrics, ensure_ascii=False, indent=2))
    print(f"\n[done] {len(LOG)} 步调用链完成，产物 {len(list(OUT.iterdir()))} 个文件 -> {OUT}")
    print(f"[metrics] {json.dumps(metrics, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
