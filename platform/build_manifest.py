#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从练习库实际文件生成平台数据 manifest.js。

用法：python platform/build_manifest.py
输出：platform/manifest.js（window.DH_MANIFEST = {...}）

设计要点：
- 章节/练习元数据写在下方 CHAPTERS；产出物清单扫描各章 output/ 得到，
  保证平台展示的文件与磁盘一致。
- 文本类文件（CSV/MD/JSON/TXT/GEOJSON/OBJ/SVG/HTML）内联进 manifest；
- PNG 内联为 base64 data URI。
  目的：预览渲染完全不依赖相对路径请求。这样无论双击 index.html（file://）
  还是被 WorkBuddy 预览服务以 http://127.0.0.1:<port>/static-html/... 提供，
  展厅 / 图谱 / 缩略图都能直接渲染，不会因服务未映射兄弟目录而 404。
- path 字段保留为相对 platform/ 的路径，供「新窗口打开」降级使用。
"""

from __future__ import annotations

import base64
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM = ROOT / "platform"
OUT = PLATFORM / "manifest.js"

# 文本类文件内联（含自包含 HTML）；PNG 走 base64 data URI
INLINE_EXT = {".csv", ".md", ".json", ".txt", ".geojson", ".obj", ".svg", ".html"}
# 需要 base64 内联的二进制类型 -> data URI MIME
INLINE_BINARY = {".png": "image/png"}
# 预览时的扩展名 -> 类型
EXT_KIND = {
    ".html": "html", ".svg": "svg", ".png": "png", ".csv": "csv",
    ".md": "md", ".json": "json", ".txt": "text", ".geojson": "json",
    ".obj": "obj",
}

# 章节与练习元数据。title/tool/cmd/goal 均据各章 README 提炼。
CHAPTERS = [
    {
        "id": "02", "dir": "ch02-text-mining", "no": "第 2 章",
        "title": "数字人文研究的新范式", "topic": "文本挖掘与网络",
        "textbook": "教材第 15 章第二节、第 3 章可视化分析", "tag": "文本",
        "exercises": [
            {"id": "2-A", "title": "文本挖掘入门：词云 + TF-IDF",
             "goal": "对《红楼梦》模拟语料分词、统计词频，比较前后 40 回的特征词漂移。",
             "tool": "jieba / wordcloud / sklearn（原版）；标准库（lite 版）",
             "cmd": "python 2a_text_mining_lite.py"},
            {"id": "2-B", "title": "红楼梦对话网络",
             "goal": "从对话中抽取人物共现，构建网络并计算节点度数，识别核心人物。",
             "tool": "networkx / matplotlib（含离线 SVG 回退）",
             "cmd": "python 2b_dialog_network.py"},
        ],
    },
    {
        "id": "03", "dir": "ch03-corpus", "no": "第 3 章",
        "title": "数字人文与语言学", "topic": "语料库与句法",
        "textbook": "教材第 7 章", "tag": "语言",
        "exercises": [
            {"id": "3-A", "title": "语料库搭配词统计",
             "goal": "以关键词为中心统计窗口共现词，计算频次、平均距离与互信息 MI。",
             "tool": "jieba / matplotlib（原版）；标准库（lite 版）",
             "cmd": "python 3a_collocation_lite.py --keyword 雨 --window 5"},
            {"id": "3-B", "title": "依存句法树",
             "goal": "解析文学名句的依存结构，生成可交互的依存树页面。",
             "tool": "spaCy + zh_core_web_sm（原版）；规则近似（lite 版）",
             "cmd": "python 3b_dependency_tree_lite.py"},
        ],
    },
    {
        "id": "04", "dir": "ch04-literature", "no": "第 4 章",
        "title": "数字人文与文学", "topic": "主题与情感",
        "textbook": "教材第 8 章", "tag": "文学",
        "exercises": [
            {"id": "4-A", "title": "主题建模与聚类",
             "goal": "对现代诗做 TF-IDF 向量化与 KMeans 聚类，提取各簇主题词。",
             "tool": "gensim LDA（原版）；TF-IDF + KMeans（lite 版）",
             "cmd": "python 4a_topic_clusters_lite.py --num-topics 5"},
            {"id": "4-B", "title": "情感曲线",
             "goal": "按章切分小说，逐章情感打分并绘制曲线，对照情节起伏。",
             "tool": "SnowNLP（原版）；情感词典（lite 版）",
             "cmd": "python 4b_sentiment_lite.py"},
        ],
    },
    {
        "id": "05", "dir": "ch05-geo", "no": "第 5 章",
        "title": "数字人文与地理", "topic": "空间与轨迹",
        "textbook": "教材第 10 章第三节", "tag": "地理",
        "exercises": [
            {"id": "5-A", "title": "唐代诗人出生地地图",
             "goal": "整理诗人出生地坐标，导出 GeoJSON，叠加到地图上。",
             "tool": "requests + Nominatim / QGIS（原版）；内置坐标（lite 版）",
             "cmd": "python 5a_poet_map_lite.py"},
            {"id": "5-B", "title": "轨迹地图",
             "goal": "用 10 个城市-事件节点与 6 条路线，做可点击筛选的游历轨迹地图。",
             "tool": "Leaflet CDN（原版）；内联 SVG + 原生 JS（离线版）",
             "cmd": "python 5b_offline_map.py"},
        ],
    },
    {
        "id": "06", "dir": "ch06-philosophy", "no": "第 6 章",
        "title": "数字人文与哲学", "topic": "知识图谱",
        "textbook": "教材第 1 章（作为方法练习）", "tag": "哲学",
        "exercises": [
            {"id": "6-A", "title": "存在主义哲学概念知识图谱",
             "goal": "把哲学家与概念组织为节点，按影响/反对/继承三类关系建图并布局。",
             "tool": "D3 CDN（原版）；纯 Python 力导向 + 内联 SVG/JS（lite 版）",
             "cmd": "python 6a_knowledge_graph_lite.py"},
        ],
    },
    {
        "id": "07", "dir": "ch07-music", "no": "第 7 章",
        "title": "数字人文与音乐", "topic": "音频与网络",
        "textbook": "教材第 13 章第二节", "tag": "音乐",
        "exercises": [
            {"id": "7-A", "title": "音频频谱与音乐风格分类",
             "goal": "提取频谱特征做 KMeans 聚类，与真实风格标签对比。",
             "tool": "librosa + sklearn（原版）；Goertzel 频谱 + 纯 Python KMeans（lite 版）",
             "cmd": "python 7a_spectrogram_lite.py"},
            {"id": "7-B", "title": "音乐合作网络",
             "goal": "构建音乐人合作网络，计算 PageRank 与度数并绘制网络图。",
             "tool": "networkx + matplotlib（原版）；纯 Python PageRank + SVG（lite 版）",
             "cmd": "python 7b_music_network_lite.py"},
        ],
    },
    {
        "id": "08", "dir": "ch08-news", "no": "第 8 章",
        "title": "数字人文与新闻", "topic": "采集与分类",
        "textbook": "教材第 11 章、第 14 章第三节", "tag": "新闻",
        "exercises": [
            {"id": "8-A", "title": "新闻网络爬虫",
             "goal": "解析 RSS 抓取新闻，按日期统计篇数；无网络时回退本地样例。",
             "tool": "urllib + xml.etree（标准库），可选 requests / matplotlib",
             "cmd": "python 8a_news_crawler.py --offline"},
            {"id": "8-B", "title": "新闻摘要与自动分类",
             "goal": "用关键词规则做提取式摘要与五类分类，输出混淆矩阵。",
             "tool": "Python 标准库",
             "cmd": "python 8b_news_summary.py"},
        ],
    },
    {
        "id": "09", "dir": "ch09-art", "no": "第 9 章",
        "title": "数字人文与艺术", "topic": "风格与三维",
        "textbook": "教材第 9 章", "tag": "艺术",
        "exercises": [
            {"id": "9-A", "title": "绘画风格聚类",
             "goal": "从合成色彩特征做 KMeans 聚类，核对簇与画家风格的对应。",
             "tool": "Python 标准库 + common/viz.py",
             "cmd": "python 9a_style_clustering.py"},
            {"id": "9-B", "title": "三维文物转台",
             "goal": "生成 OBJ 网格与旋转帧，做成可在浏览器播放的文物转台。",
             "tool": "Python 标准库（OBJ + SVG 帧 + HTML 播放器）",
             "cmd": "python 9b_rotating_relic.py"},
        ],
    },
    {
        "id": "10", "dir": "ch10-history", "no": "第 10 章",
        "title": "数字人文与历史", "topic": "关系与实体",
        "textbook": "教材第 10 章", "tag": "历史",
        "exercises": [
            {"id": "10-A", "title": "历史人物关系网络",
             "goal": "从关系表建图，用 PageRank 找出网络中的关键人物。",
             "tool": "Python 标准库（纯 Python PageRank + SVG）",
             "cmd": "python 10a_history_network.py"},
            {"id": "10-B", "title": "历史文本 NER",
             "goal": "用词典与上下文规则抽取人名、地名、官职，输出标注文本。",
             "tool": "词典 + 上下文规则（零依赖）",
             "cmd": "python 10b_ner.py"},
        ],
    },
    {
        "id": "11", "dir": "ch11-media", "no": "第 11 章",
        "title": "数字人文与传播", "topic": "推荐与茧房",
        "textbook": "教材第 11 章第二节", "tag": "传播",
        "exercises": [
            {"id": "11-A", "title": "基于物品的协同过滤",
             "goal": "用余弦相似度做推荐，以留一法评估命中率。",
             "tool": "Python 标准库",
             "cmd": "python 11a_recommender.py"},
            {"id": "11-B", "title": "信息茧房可视化",
             "goal": "用兴趣熵与首位占比观察 12 周内兴趣集中的变化。",
             "tool": "Python 标准库 + common/viz.py",
             "cmd": "python 11b_filter_bubble.py"},
        ],
    },
    {
        "id": "12", "dir": "ch12-metaverse", "no": "第 12 章",
        "title": "数字人文与元宇宙", "topic": "展陈与扫描",
        "textbook": "教材第 12 章", "tag": "元宇宙",
        "exercises": [
            {"id": "12-A", "title": "虚拟展厅",
             "goal": "用展品数据生成可导航的虚拟展厅 HTML。",
             "tool": "Python 生成 HTML + 原生 JS + SVG",
             "cmd": "python 12a_virtual_gallery.py"},
            {"id": "12-B", "title": "数字文物扫描流程",
             "goal": "模拟多角度扫描帧，拼接出网格并输出接触图。",
             "tool": "Python 标准库（SVG 模拟帧 + OBJ 网格）",
             "cmd": "python 12b_3d_scan.py"},
        ],
    },
    {
        "id": "13", "dir": "ch13-writing", "no": "第 13 章",
        "title": "数字人文与文艺创作", "topic": "创意写作",
        "textbook": "教材第 13 章", "tag": "创作",
        "exercises": [
            {"id": "13-A", "title": "AI 辅助诗歌创作",
             "goal": "从提示词到定稿，比较初稿与终稿的修改轨迹。",
             "tool": "提示词模板 + 文本对照（离线数据）",
             "cmd": "python 13a_poem_workflow.py"},
            {"id": "13-B", "title": "AI 辅助小说世界观构建",
             "goal": "检查世界观设定的字数与维度覆盖，对照首章落地情况。",
             "tool": "Python 标准库（覆盖率检查）",
             "cmd": "python 13b_worldbuilding.py"},
        ],
    },
    {
        "id": "14", "dir": "ch14-ethics", "no": "第 14 章",
        "title": "数字人文与新闻伦理", "topic": "检测与隐私",
        "textbook": "教材第 14 章", "tag": "伦理",
        "exercises": [
            {"id": "14-A", "title": "AI 生成文本检测",
             "goal": "用句长、双字多样性与套语密度做规则检测，核对混淆矩阵。",
             "tool": "Python 标准库",
             "cmd": "python 14a_ai_detector.py"},
            {"id": "14-B", "title": "数据隐私自查",
             "goal": "审查应用权限清单，按风险与必要性排序并给出收紧建议。",
             "tool": "Python 标准库（权限复核 + 风险打分）",
             "cmd": "python 14b_privacy_audit.py"},
        ],
    },
    {
        "id": "15", "dir": "ch15-publishing", "no": "第 15 章",
        "title": "数字人文与出版", "topic": "排版与引用",
        "textbook": "教材第 14 章第三节、第 15 章", "tag": "出版",
        "exercises": [
            {"id": "15-A", "title": "LaTeX 排版学术短文",
             "goal": "检查 LaTeX 结构与引用完整性，生成排版清单与预览。",
             "tool": "Python 标准库（文本检查）+ LaTeX（可选编译）",
             "cmd": "python 15a_latex_check.py"},
            {"id": "15-B", "title": "文献管理与引用核对",
             "goal": "解析 BibTeX，核对正文引用与文献表的一致性并统计。",
             "tool": "Python 标准库（BibTeX 解析）",
             "cmd": "python 15b_bibtex_manager.py"},
        ],
    },
]


def rel(path: Path) -> str:
    """相对 platform/ 目录的正斜杠路径（页面在 platform/ 下，file:// 直接解析）。

    manifest 里的 path 字段由 index.html 以相对路径加载 iframe / img，
    基准目录是 platform/，因此必须带 ../ 回到项目根，否则全部 404。
    """
    return "../" + path.relative_to(ROOT).as_posix()


def inline_content(p: Path) -> str:
    """返回可直接渲染的内联内容：文本原文 / HTML / SVG，或 PNG 的 data URI。"""
    ext = p.suffix.lower()
    if ext in INLINE_BINARY:
        data = base64.b64encode(p.read_bytes()).decode("ascii")
        return f"data:{INLINE_BINARY[ext]};base64,{data}"
    if ext in INLINE_EXT:
        try:
            return p.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            return p.read_text(encoding="utf-8", errors="replace")
    return ""


def scan_artifacts(chapter_dir: str, exercise_id: str) -> list[dict]:
    """扫描 output/ 下的产出物，按练习编号前缀归属，其余归入章节公用。"""
    out_dir = ROOT / chapter_dir / "output"
    if not out_dir.exists():
        return []
    prefix = exercise_id.lower().replace("-", "")  # 2a / 10b
    digit = re.match(r"(\d+)", exercise_id).group(1)
    results = []
    for p in sorted(out_dir.rglob("*")):
        if not p.is_file():
            continue
        name = p.name
        low = name.lower()
        # 归属判断：文件名以本练习编号开头，或无编号时按 A/B 语义归到第一个练习
        m = re.match(r"^(\d+)([ab])_", low)
        if m:
            owner = f"{m.group(1)}-{m.group(2).upper()}"
        else:
            owner = None  # 未编号文件由调用方按练习顺序轮转/共用
        kind = EXT_KIND.get(p.suffix.lower(), "text")
        item = {
            "name": name,
            "path": rel(p),
            "kind": kind,
            "owner": owner,
            "size": p.stat().st_size,
        }
        content = inline_content(p)
        if content:
            item["content"] = content
        results.append(item)
    return results


# 综合项目清单：每个项目一个目录，标题/副标题在此登记，其余从产物自动生成。
META_PROJECTS = [
    ("meta-hongloumeng", "《红楼梦》数字人文全景档案",
     "6 个工具、1 条数据流：从语料到可逛的综合展厅"),
    ("meta-poet", "一位唐代诗人的数字行旅",
     "5 个工具、1 条数据流：从籍贯轨迹到意象语义场"),
    ("meta-news", "从新闻到舆论：传媒事件全链条分析",
     "7 个工具、1 条数据流：从新闻采集到综合研究报告"),
    ("meta-relic", "文物数字生命史",
     "5 个工具、1 条数据流：从 3D 扫描到数字特展图录"),
]


def build_one_meta_project(dirname: str, title: str, subtitle: str) -> dict:
    """扫描单个综合项目：调用日志 + 指标 + 产物 + 报告。

    步骤说明从 pipeline_log.json 的 tool/input/output/note 自动生成，
    因此新增项目只需在 META_PROJECTS 登记，无需在此硬编码步骤文案。
    """
    empty = {"id": dirname, "present": False, "title": title, "subtitle": subtitle,
             "steps": [], "artifacts": [], "metrics": {}, "report": ""}
    base = ROOT / dirname
    if not (base / "output").exists():
        return empty

    def load_json(name: str):
        p = base / "output" / name
        if not p.exists():
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8-sig"))
        except (ValueError, UnicodeDecodeError):
            return None

    log = load_json("pipeline_log.json") or []
    metrics = load_json("metrics.json") or {}

    # 步骤说明直接取自编排器的调用日志，保证与真实执行一致
    steps = []
    for raw in log:
        steps.append({
            "no": str(raw.get("step", "")),
            "tool": raw.get("tool", ""),
            "what": raw.get("note", ""),
            "input": raw.get("input", ""),
            "output": "、".join(raw.get("output", [])),
            "files": raw.get("output", []),
            "note": "",
        })

    # 扫描产物（含子目录，如采集帧）
    arts = []
    out_base = base / "output"
    for p in sorted(out_base.rglob("*")):
        if not p.is_file():
            continue
        kind = EXT_KIND.get(p.suffix.lower(), "text")
        # 子目录文件的 name 用相对 output 的路径，避免 photo_01.svg 等多个同名冲突
        name = p.relative_to(out_base).as_posix()
        item = {"name": name, "path": rel(p), "kind": kind, "size": p.stat().st_size}
        content = inline_content(p)
        if content:
            item["content"] = content
        arts.append(item)

    report_path = base / "report.md"
    report = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    # 报告在根目录，显式加入产物清单供弹层预览
    if report_path.exists():
        arts.append({
            "name": "report.md", "path": rel(report_path), "kind": "md",
            "size": report_path.stat().st_size,
            "content": report,
        })
    return {
        "id": dirname, "present": True, "title": title, "subtitle": subtitle,
        "steps": steps, "artifacts": arts, "metrics": metrics, "report": report,
    }


def build_meta_project() -> dict:
    """兼容字段：返回第一个综合项目（红楼梦），供现有视图使用。"""
    return build_one_meta_project(*META_PROJECTS[0])


def build_meta_projects() -> list[dict]:
    """返回全部综合项目。"""
    return [build_one_meta_project(*p) for p in META_PROJECTS]


def build() -> dict:
    chapters = []
    for ch in CHAPTERS:
        arts = scan_artifacts(ch["dir"], ch["exercises"][0]["id"])
        exercises = []
        for idx, ex in enumerate(ch["exercises"]):
            own = [a for a in arts if a["owner"] == ex["id"]]
            # 未编号产出物：归到本章第一个练习，保证每个文件都有归属
            if idx == 0:
                own = own + [a for a in arts if a["owner"] is None]
            exercises.append({
                **ex,
                "chapter": ch["id"],
                "artifacts": [{k: v for k, v in a.items() if k != "owner"} for a in own],
            })
        chapters.append({
            "id": ch["id"], "no": ch["no"], "title": ch["title"],
            "topic": ch["topic"], "textbook": ch["textbook"], "tag": ch["tag"],
            "dir": ch["dir"], "exercises": exercises,
        })

    rubric_path = ROOT / "common" / "rubric.md"
    rubric = rubric_path.read_text(encoding="utf-8") if rubric_path.exists() else ""

    metas = build_meta_projects()
    meta = metas[0] if metas else build_meta_project()  # 兼容字段：第一个项目

    total_ex = sum(len(c["exercises"]) for c in chapters)
    total_art = (sum(len(e["artifacts"]) for c in chapters for e in c["exercises"])
                 + sum(len(m["artifacts"]) for m in metas))
    return {
        "meta": {
            "title": "《数字人文教程》步步练",
            "subtitle": "14 章 · 27 项练习 · 4 个综合项目 · 离线可复现的数字人文实验平台",
            "chapters": len(chapters), "exercises": total_ex, "artifacts": total_art,
            "built": datetime.now().strftime("%Y-%m-%d %H:%M"),
        },
        "chapters": chapters,
        "rubric": rubric,
        "metaProject": meta,       # 向后兼容：红楼梦项目
        "metaProjects": metas,     # 全部 4 个综合项目
    }


def main() -> None:
    data = build()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # </script> 出现在文本里会提前闭合脚本标签，转义掉
    payload = payload.replace("</script", "<\\/script")
    OUT.write_text(
        "/* 由 platform/build_manifest.py 自动生成，请勿手动编辑 */\n"
        "window.DH_MANIFEST = " + payload + ";\n",
        encoding="utf-8",
    )
    print(f"[ok] {OUT.relative_to(ROOT)}  "
          f"{data['meta']['chapters']} 章 / {data['meta']['exercises']} 练习 / "
          f"{data['meta']['artifacts']} 产出物 / {len(payload)} 字符")


if __name__ == "__main__":
    main()
