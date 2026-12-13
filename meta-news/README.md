# 综合项目三 · 从新闻到舆论：传媒事件全链条分析

把六个章节练习的核心函数串成一条数据流，围绕同一批样例新闻完成一次从采集到报告的传媒研究模拟。

## 数据流

```
样例新闻 →[8-A 采集]→ 逐日统计 →[8-B 分类摘要]→ 五类新闻 + 摘要
        →[10-B NER]→ 机构/地名实体 →[6-A 图谱]→ 新闻—实体关联图
分类结果 →[11-B 茧房]→ 兴趣漂移与熵
新闻标题 →[14-A AI检测]→ 文本嫌疑分
前六步   →[12-A 展厅]→ 可逛的传媒事件数字展
全部产物 →[15-B 报告]→ 核对文献 + 综合研究报告
```

## 运行

```bash
python run_pipeline.py
```

只用 Python 3.10+ 标准库与 `common/viz.py`，无第三方包、无网络。脚本通过 importlib 动态载入各章模块，复用 `8b.classify/summarize`、`10b.LEXICON`、`6a.layout`、`14a.features`、`12a.build_html`、`15b.parse_bib` 等函数，不复制算法。八步调用链。

## 目录

- `run_pipeline.py`：数据流编排器，八步依次调用，记录 `output/pipeline_log.json`
- `data/sample_news.csv`：离线样例新闻 30 条（复制自第 8 章）
- `data/references.bib`：示例文献库（复制自第 15 章）
- `output/`：15 个产物（逐日统计、分类表、实体表、关联图、茧房图、AI 检测表、综合展厅、文献核对、日志、指标）
- `report.md`：综合研究报告（由步骤 8 生成）
- `output/final_gallery.html`：传媒事件综合展厅
- `output/entity_graph.html`：新闻—实体关联图

## 复用到真实研究

替换 `data/sample_news.csv` 为合规采集的真实语料，按研究目的重新标定 NER 词典与 AI 检测阈值，重跑即可。分类摘要与报告生成函数无需改动。

## 边界

样例新闻、NER 词典、兴趣窄化与 AI 检测均为教学演示，所有数值不构成对任何真实媒体事件或文本的分析结论。详见 `report.md` 第四节。
