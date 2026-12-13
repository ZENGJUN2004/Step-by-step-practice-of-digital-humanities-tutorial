# 综合项目四 · 文物数字生命史

把四个章节练习的核心函数串成一条数据流，模拟一件文物从扫描到策展的数字化全过程。

## 数据流

```
采集参数 →[12-B 3D扫描]→ 多角度帧 + 接触表 + 网格
        →[9-B 文物转台]→ 可旋转的文物展示
色彩样本 →[9-A 风格聚类]→ 风格归类（断代/归类演示）
前几步   →[12-A 展厅]→ 数字博物馆特展
全部展品 →[15-B 图录]→ 核对文献 + 数字图录
```

## 运行

```bash
python run_pipeline.py
```

只用 Python 3.10+ 标准库与 `common/viz.py`，无第三方包、无网络。复用 `12b.photo_svg/contact_sheet/fragment_obj`、`9b.write_obj/frame_svg`、`9a.make_image/features/zscore`、`12a.build_html`、`15b.parse_bib` 等函数，不复制算法。

## 目录

- `run_pipeline.py`：数据流编排器，五步依次调用，记录 `output/pipeline_log.json`
- `data/exhibits.json`：展品数据（复制自第 12 章）
- `data/references.bib`：示例文献库（复制自第 15 章）
- `data/exhibit_plan.json`：特展展品说明，由步骤 4 生成
- `output/`：37 个产物文件（采集帧、接触表、OBJ 网格、旋转转台、聚类表、特展、图录、日志、指标）
- `report.md`：综合研究报告
- `output/final_gallery.html`：数字特展
- `output/relic_turntable.html`：360° 旋转展示（帧已内联）

## 复用到真实项目

替换采集帧为实测影像、网格为扫描重建结果、色彩样本为真实作品高清图，重跑即可。网格生成、聚类、展厅、图录函数无需改动。

## 边界

所有文物与风格样本均为程序化教学模型，不构成文物鉴定或艺术史结论。详见 `report.md` 第四节。
