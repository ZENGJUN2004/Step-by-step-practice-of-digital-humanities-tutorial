# 综合项目二 · 一位唐代诗人的数字行旅

把五个章节练习的核心函数串成一条数据流，围绕"唐代诗人"完成一次从地理到文本的综合分析。

## 数据流

```
诗人表 →[5-A 籍贯]→ 出生地 GeoJSON / 地图
       →[5-B 轨迹]→ 行旅交互地图（地理点串成路线）
诗歌语料 →[4-A 主题]→ 意象主题簇
        →[4-B 情感]→ 逐诗情感曲线
        →[3-A 搭配]→ "明月"意象语义场
五步产物 →[12-A 展厅]→ "诗人行旅数字展"
```

## 运行

```bash
python run_pipeline.py
```

只用 Python 3.10+ 标准库与 `common/viz.py`，无第三方包、无网络。脚本通过 importlib 动态载入各章 lite 模块，复用其纯函数，不复制算法。

## 目录

- `run_pipeline.py`：数据流编排器，六步依次调用，记录 `output/pipeline_log.json`
- `data/poets.csv`：诗人籍贯表（复制自第 5 章）
- `data/trajectories.json`：行旅轨迹示例（复制自第 5 章）
- `data/poems_tang.txt`：教学用唐诗节选（23 首，见 report.md 边界说明）
- `data/exhibits.json`：展厅展品说明，由步骤 6 生成
- `output/`：13 个产物（GeoJSON、SVG 图、CSV 数据表、2 个交互 HTML、日志、指标）
- `report.md`：综合研究报告
- `output/final_gallery.html`：可逛的综合展厅

## 复用到真实研究

替换 `data/poems_tang.txt` 为权威诗集、`data/poets.csv` 与 `data/trajectories.json` 为考据数据，重跑即可。诗歌格式需为 `【作者《篇名》（四位年份）】\n正文`。无需改动任何工具函数。
