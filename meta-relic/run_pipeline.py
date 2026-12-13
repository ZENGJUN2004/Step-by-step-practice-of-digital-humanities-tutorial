#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""综合项目《文物数字生命史》· 数据流编排器

把四个章节练习的核心函数抽出来，围绕"一件文物的数字化"依次调用：

  采集参数 →[12-B 3D扫描]→ 多角度帧 + 接触表 + 网格
          →[9-B 文物转台]→ 可旋转的文物展示
  色彩样本 →[9-A 风格聚类]→ 风格归类（断代/归类演示）
  前几步   →[12-A 展厅]→ 数字博物馆特展
  全部展品 →[15-B 图录]→ 核对文献 + 数字图录

不复制任何算法：采集帧、网格、旋转帧、颜色特征、KMeans、展厅、BibTeX
解析都复用对应练习的函数，本脚本只贯通数据流与统一输出。

用法：python meta-relic/run_pipeline.py
依赖：Python 3.10+ 标准库；复用 common/viz.py。无第三方包、无网络。
"""
from __future__ import annotations

import html
import importlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = Path(__file__).resolve().parent
DATA = META / "data"
OUT = META / "output"
EXHIBITS = DATA / "exhibits.json"
BIB = DATA / "references.bib"

for sub in ("common", "ch09-art", "ch12-metaverse", "ch15-publishing"):
    sys.path.insert(0, str(ROOT / sub))

viz = importlib.import_module("viz")
m12b = importlib.import_module("12b_3d_scan")   # photo_svg / contact_sheet / fragment_obj / ANGLES
m9b = importlib.import_module("9b_rotating_relic")  # write_obj / frame_svg / html_player / FRAMES
m9a = importlib.import_module("9a_style_clustering")  # make_image / features / zscore / STYLES
m12a = importlib.import_module("12a_virtual_gallery")  # build_html
m15b = importlib.import_module("15b_bibtex_manager")  # parse_bib

LOG: list[dict] = []


def log(step: str, tool: str, inp: str, out: list[str], note: str) -> None:
    LOG.append({"step": step, "tool": tool, "input": inp,
                "output": [Path(o).name for o in out], "note": note})
    print(f"[{step}] {tool} ← {inp}")
    print(f"       → {', '.join(Path(o).name for o in out)}")


def step1_scan() -> dict:
    """12-B：3D 扫描。复用 photo_svg / contact_sheet / fragment_obj。"""
    photos = OUT / "scan_photos"
    photos.mkdir(parents=True, exist_ok=True)
    for i, angle in enumerate(m12b.ANGLES, 1):
        viz.write_text(photos / f"photo_{i:02d}.svg", m12b.photo_svg(angle))
    # contact_sheet 引用相对路径 scan_photos/photo_XX.svg，与 output/ 基准一致，可直接写
    viz.write_text(OUT / "scan_contact_sheet.svg", m12b.contact_sheet(len(m12b.ANGLES)))
    # fragment_obj 硬编码写 output/fragment_mesh.obj（相对 cwd），临时 chdir 到 META 复用
    prev = Path.cwd()
    try:
        os.chdir(META)
        nv, nf = m12b.fragment_obj()
    finally:
        os.chdir(prev)
    log("1", "12-B 3D 扫描", f"{len(m12b.ANGLES)} 个采集视角",
        [OUT / "scan_contact_sheet.svg", OUT / "fragment_mesh.obj"],
        f"复用 12b.photo_svg / contact_sheet / fragment_obj；{nv} 顶点 / {nf} 面，程序化非重建")
    return {"angles": len(m12b.ANGLES), "vertices": nv, "faces": nf}


def step2_turntable() -> dict:
    """9-B：文物转台。复用 write_obj / frame_svg / html_player。"""
    nv, nf = m9b.write_obj(OUT / "relic_mesh.obj")
    # 用 9b 的 frame_svg 生成一个可播放页；html_player 引用相对帧文件，这里内联帧到页面
    frames_dir = OUT / "relic_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    for i in range(m9b.FRAMES):
        angle = i * 360.0 / m9b.FRAMES
        viz.write_text(frames_dir / f"frame_{i:02d}.svg", m9b.frame_svg(angle, i))
    # 生成内联旋转页：把每帧 SVG 直接嵌入，避免相对路径在预览服务下失效
    frame_svgs = [(frames_dir / f"frame_{i:02d}.svg").read_text(encoding="utf-8")
                  for i in range(m9b.FRAMES)]
    slides = "".join(f'<div class="slide">{svg}</div>' for svg in frame_svgs)
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>文物转台 · 综合项目</title>
<style>body{{font-family:"Microsoft YaHei",sans-serif;margin:2em auto;max-width:520px;text-align:center;background:#20242b;color:#eee}}
.slide{{display:none}}.slide.active{{display:block}}button{{background:#3c4450;color:#eee;border:1px solid:#5a6472;border:1px solid #5a6472;border-radius:6px;padding:6px 16px;margin:8px;cursor:pointer}}</style></head><body>
<h1>青釉陶罐 · 360° 转台</h1><p><small>复用 9-B 的旋转帧函数；程序化网格，教学演示</small></p>
{slides}
<div><button onclick="step(-1)">← 上一帧</button><button onclick="step(1)">下一帧 →</button></div>
<script>var n={m9b.FRAMES},cur=0;var s=document.querySelectorAll('.slide');s[0].classList.add('active');
function step(d){{s[cur].classList.remove('active');cur=(cur+d+n)%n;s[cur].classList.add('active')}}
setInterval(function(){{step(1)}},900);</script></body></html>"""
    viz.write_text(OUT / "relic_turntable.html", page)
    log("2", "9-B 文物转台", f"程序化网格 {nv} 顶点 / {nf} 面 → {m9b.FRAMES} 帧",
        [OUT / "relic_mesh.obj", OUT / "relic_turntable.html"],
        "复用 9b.write_obj / frame_svg；旋转帧内联，播放不依赖路径")
    return {"vertices": nv, "faces": nf, "frames": m9b.FRAMES}


def step3_style() -> dict:
    """9-A：风格聚类。复用 make_image / features / zscore + viz.kmeans。"""
    styles = list(m9a.STYLES)
    per = 5
    names, feats, labels = [], [], []
    idx = 0
    for style in styles:
        for j in range(per):
            idx += 1
            img = m9a.make_image(style, seed=2000 + idx)
            names.append(f"{style}_{j+1:02d}")
            feats.append(m9a.features(img))
            labels.append(style)
    viz.write_csv(OUT / "relic_features.csv",
                  ["name", "gold", "r", "g", "b", "contrast", "saturation", "dark", "warm", "edge"],
                  [[n, g] + f for n, g, f in zip(names, labels, feats)])
    z = m9a.zscore(feats)
    pred, _ = viz.kmeans(z, k=len(styles), seed=42, iters=60)
    viz.write_csv(OUT / "relic_style_cluster.csv", ["name", "gold", "cluster"],
                  [[n, g, c] for n, g, c in zip(names, labels, pred)])
    correct = sum(1 for g, p in zip(labels, pred) if g == styles[p])
    # 标签置换评估：按多数簇重命名后再算，避免假低分（与第 9 章修正一致）
    mapped = 0
    for c in range(len(styles)):
        majority = Counter(g for g, p in zip(labels, pred) if p == c).most_common(1)
        if majority:
            mapped += sum(1 for g, p in zip(labels, pred) if p == c and g == majority[0][0])
    viz.write_csv(OUT / "style_evaluation.csv", ["metric", "value"],
                  [["样本数", len(names)], ["原始准确率", round(correct / len(names), 4)],
                   ["标签置换后准确率", round(mapped / len(names), 4)]])
    palette = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad"]
    viz.svg_scatter(OUT / "style_scatter.svg", "9-A · 文物色彩风格聚类（前两维特征）",
                    [(f[0], f[1], f"{styles[p]}_{i}", palette[p % len(palette)])
                     for i, (f, p) in enumerate(zip(feats, pred))])
    log("3", "9-A 风格聚类", f"{len(names)} 个色彩样本 / {len(styles)} 种风格",
        [OUT / "relic_style_cluster.csv", OUT / "style_evaluation.csv", OUT / "style_scatter.svg"],
        f"复用 9a.make_image / features / zscore；置换后准确率 {mapped}/{len(names)}")
    return {"samples": len(names), "styles": len(styles), "accuracy": round(mapped / len(names), 4)}


def step4_gallery(scan: dict) -> None:
    """12-A：把前几步产物包装成展品，复用 build_html 生成特展。"""
    exhibits = [
        {"id": "p", "title": "多角度采集", "era": "12-B 3D扫描", "color": "#7fa9a0",
         "desc": f"{scan['angles']} 个模拟采集视角组成接触表；这是扫描流程的示意，不是真实照片重建。"},
        {"id": "m", "title": "陶片近似网格", "era": "12-B 网格", "color": "#c99a6a",
         "desc": f"由极坐标公式生成 {scan['vertices']} 顶点 / {scan['faces']} 面的 OBJ 网格，用于说明几何重建的数据结构。"},
        {"id": "t", "title": "文物转台", "era": "9-B 转台", "color": "#8e9fbe",
         "desc": "程序化陶罐的 360° 旋转展示，12 帧内联播放；网格由 9-B 的母线旋转函数生成。"},
        {"id": "s", "title": "风格归类", "era": "9-A 风格聚类", "color": "#b58fa8",
         "desc": "对程序生成的色彩样本提特征并做 KMeans 聚类，演示如何用无监督方法辅助风格归类。"},
        {"id": "c", "title": "策展说明", "era": "12-A 策展", "color": "#9aa0a6",
         "desc": "本特展由纯 HTML + SVG 生成，所有展品来自前几步的真实产物，无外部依赖。"},
    ]
    viz.write_text(DATA / "exhibit_plan.json", json.dumps(exhibits, ensure_ascii=False, indent=2))
    viz.write_text(OUT / "final_gallery.html", m12a.build_html(exhibits, "文物数字生命史 · 数字特展"))
    log("4", "12-A 虚拟展厅", "前几步产物 → 5 件展品",
        [OUT / "final_gallery.html", DATA / "exhibit_plan.json"],
        "复用 12a.build_html；把综合项目打包成可逛的数字特展")


def step5_catalog(style: dict) -> None:
    """15-B 图录：复用 parse_bib 核对文献，生成数字图录 HTML。"""
    entries = m15b.parse_bib(BIB.read_text(encoding="utf-8"))
    viz.write_csv(OUT / "catalog_bib.csv",
                  ["key", "title", "author", "year"],
                  [[e["key"], e["title"], e["author"], e["year"]] for e in entries])
    lis = "".join(
        f"<li><b>{html.escape(e['title'])}</b> — {html.escape(e['author'])} ({html.escape(e['year'])})</li>"
        for e in entries)
    catalog = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>数字特展图录</title>
<style>body{{font-family:"Microsoft YaHei",sans-serif;max-width:760px;margin:36px auto;padding:0 20px;line-height:1.7}}
h1{{font-size:22px;border-bottom:2px solid #ddd;padding-bottom:8px}}li{{margin-bottom:10px}}small{{color:#777}}</style></head><body>
<h1>文物数字生命史 · 特展图录</h1>
<p><small>展览含 5 件展品：多角度采集、陶片网格、文物转台、风格归类、策展说明。全部由程序化数据生成，教学演示。</small></p>
<h2>展品清单</h2>
<ol><li>多角度采集接触表（12 视角）</li><li>陶片近似网格（OBJ）</li>
<li>青釉陶罐 360° 转台（12 帧）</li><li>色彩风格聚类（{style['samples']} 样本 / {style['styles']} 风格）</li>
<li>策展说明</li></ol>
<h2>参考方法文献（复用 15-B 解析，{len(entries)} 条）</h2>
<ol>{lis}</ol>
<p><small>文献为教学示例条目，正式引用前须核对完整元数据与开放获取状态。</small></p>
</body></html>"""
    viz.write_text(OUT / "catalog.html", catalog)
    log("5", "15-B 数字图录", f"{len(entries)} 条参考文献",
        [OUT / "catalog.html", OUT / "catalog_bib.csv"],
        "复用 15b.parse_bib 核对文献；生成数字图录，不编译 PDF")


def main() -> None:
    for f in (EXHIBITS, BIB):
        if not f.exists():
            raise SystemExit(f"数据不存在：{f}")
    OUT.mkdir(parents=True, exist_ok=True)
    scan = step1_scan()
    turntable = step2_turntable()
    style = step3_style()
    step4_gallery(scan)
    step5_catalog(style)

    viz.write_text(OUT / "pipeline_log.json", json.dumps(LOG, ensure_ascii=False, indent=2))
    metrics = {
        "scan_angles": scan["angles"],
        "scan_vertices": scan["vertices"],
        "scan_faces": scan["faces"],
        "turntable_frames": turntable["frames"],
        "style_samples": style["samples"],
        "style_accuracy": style["accuracy"],
        "bib_entries": len(m15b.parse_bib(BIB.read_text(encoding="utf-8"))),
        "steps": len(LOG),
    }
    viz.write_text(OUT / "metrics.json", json.dumps(metrics, ensure_ascii=False, indent=2))
    print(f"\n[done] {len(LOG)} 步调用链完成，产物 {len([p for p in OUT.rglob('*') if p.is_file()])} 个文件 -> {OUT}")
    print(f"[metrics] {json.dumps(metrics, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
