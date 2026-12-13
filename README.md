# 《数字人文教程》步步练

> 与教材《数字人文教程》第 2-15 章配套的可交互练习项目。
> 每项练习强调**真实操作、可复现、可展示**，30 分钟内可跑出第一版结果。

## 学习平台

打开 `platform/index.html`（双击即可，无需服务器/联网）。两大核心：

- **步骤实验室**（分步学习）：把 27 项练习拆成 81 步，每步展示「输入 → 工具 → 输出」，点击执行即可看见算法的中间状态，支持单步推进与自动播放，图表由浏览器现场绘制。
- **综合项目**（综合训练，4 个）：学完分步练习后，把不同练习的算法串成数据流，展示工具如何组合完成大项目。在平台「综合项目」视图用标签切换：
  1. 《红楼梦》数字人文全景档案（6 步：文本→网络→搭配→情感→图谱→展厅）
  2. 一位唐代诗人的数字行旅（6 步：籍贯→轨迹→主题→情感→搭配→展厅）
  3. 从新闻到舆论：传媒事件全链条分析（8 步：采集→分类→实体→图谱→茧房→检测→展厅→报告）
  4. 文物数字生命史（5 步：扫描→转台→风格聚类→展厅→图录）
  每个项目的数据流由各自的 `meta-*/run_pipeline.py` 在本机真实执行，含综合展厅与研究报告，详见各项目 README。

另有练习库、217 个产出物画廊、学习进度与评分量表。步骤数据在 `platform/steps*.js`，产出物清单由 `platform/build_manifest.py` 从各章 `output/` 与综合项目自动生成。详见 `platform/README.md`。

## 目录

| 章节 | 子目录 | 练习 |
|------|--------|------|
| 第 2 章 数字人文研究的新范式 | `ch02-text-mining/` | 2-A 文本挖掘入门、2-B 红楼梦对话网络 |
| 第 3 章 数字人文与语言学 | `ch03-corpus/` | 3-A 语料库搭配词、3-B spacy 依存树 |
| 第 4 章 数字人文与文学 | `ch04-literature/` | 4-A LDA 主题建模、4-B 情感曲线 |
| 第 5 章 数字人文与地理 | `ch05-geo/` | 5-A QGIS 唐代诗人地图、5-B Leaflet 轨迹图 |
| 第 6 章 数字人文与哲学 | `ch06-philosophy/` | 6-A 哲学概念知识图谱 |
| 第 7 章 数字人文与音乐 | `ch07-music/` | 7-A librosa 频谱+聚类、7-B 音乐合作网络 |
| 第 8 章 数字人文与新闻 | `ch08-news/` | 8-A 新闻爬虫、8-B 自动摘要分类 |
| 第 9 章 数字人文与艺术 | `ch09-art/` | 9-A ResNet 绘画分类、9-B Blender 3D 文物 |
| 第 10 章 数字人文与历史 | `ch10-history/` | 10-A CBDB 爬虫+网络、10-B HanLP NER |
| 第 11 章 数字人文与传播 | `ch11-media/` | 11-A 协同过滤推荐、11-B 信息茧房可视化 |
| 第 12 章 数字人文与元宇宙 | `ch12-metaverse/` | 12-A Three.js 虚拟展厅、12-B 3D 文物重建 |
| 第 13 章 数字人文与文艺创作 | `ch13-writing/` | 13-A LLM 诗歌、13-B LLM 小说世界观 |
| 第 14 章 数字人文与新闻伦理 | `ch14-ethics/` | 14-A AI 文本检测、14-B 数据隐私审查 |
| 第 15 章 数字人文与出版 | `ch15-publishing/` | 15-A LaTeX 排版、15-B Zotero+BibTeX |
| 综合项目一 | `meta-hongloumeng/` | 红楼梦全景：6 工具数据流 + 展厅 + 报告 |
| 综合项目二 | `meta-poet/` | 唐代诗人行旅：5 工具数据流 + 展厅 + 报告 |
| 综合项目三 | `meta-news/` | 新闻舆情全链条：7 工具数据流 + 展厅 + 报告 |
| 综合项目四 | `meta-relic/` | 文物数字生命史：5 工具数据流 + 展厅 + 图录 |
| 公共资源 | `common/` | 评分量表、工具速查表、样例数据 |

## 使用方式

1. **每个练习独立**：每个子目录有 `README.md` 说明 + 可运行代码 + 样例数据。
2. **环境准备**：Python 3.10+。每章提供一个零依赖的 `*_lite.py` 或离线脚本，默认可直接运行；原版工具脚本（jieba/spaCy/gensim/librosa/D3 等）保留供对比，需自行安装依赖。
3. **评分**：见 `common/rubric.md`（五维评分量表）。
4. **展示**：所有练习的产出物（SVG 图表、离线 HTML、CSV、诗歌、论文）都可直接用浏览器打开或用于课堂展示与互评，无 CDN / 瓦片依赖。
5. **运行入口**：从第 2 章到第 15 章共 27 个零依赖脚本，全部在当前环境验证通过，见下方命令。

## 目录编号与教材章节的对应

练习编号沿用《练习项目设计方案.md》的 2–15 编号，**不等于**教材章号。教材《数字人文教程-排版文件.docx.md》的实际结构如下：

| 练习编号 | 对应教材内容 |
|------|------|
| 第 2 章 文本挖掘 | 第 15 章第二节"数字人文研究新范式的基本特征"、第 3 章"可视化分析技术" |
| 第 3 章 语言 | 第 7 章"数字人文与语言" |
| 第 4 章 文学 | 第 8 章"数字人文与文学" |
| 第 5 章 地理 | 第 10 章第三节"历史地理分析" |
| 第 6 章 哲学 | 第 1 章"数字人文发展概况"（教材无独立哲学章，知识图谱作为方法练习） |
| 第 7 章 音乐 | 第 13 章第二节"AI 生成音乐" |
| 第 8 章 新闻 | 第 11 章"数字人文与传播"、第 14 章第三节"数字出版的现实挑战" |
| 第 9 章 艺术 | 第 9 章"数字人文与艺术" |
| 第 10 章 历史 | 第 10 章"数字人文与历史研究" |
| 第 11 章 传播 | 第 11 章第二节"个性化推荐算法" |
| 第 12 章 元宇宙 | 第 12 章"数字人文与'元宇宙'想象" |
| 第 13 章 文艺创作 | 第 13 章"数字人文与文艺创作" |
| 第 14 章 伦理 | 第 14 章"数字人文的伦理问题" |
| 第 15 章 出版 | 第 14 章第三节"数字出版的现实挑战"、第 15 章"数字人文的未来展望" |

教材另有第 2 章"数字素养"、第 4 章"虚拟现实技术"、第 5 章"人工智能关键技术"、第 6 章"提示词工程技术"，方案未设独立练习，相关内容并入第 12–14 章。

## 完成状态

- **第 2–15 章**：14 章、26 个练习全部齐备——README、脚本、样例数据、产出物、报告一应俱全。每章都有一个零依赖脚本作为默认入口，已在当前环境实际运行验证（27 个脚本全部 PASS）。
- **原版工具脚本**：jieba / spaCy / gensim / librosa / D3 / Leaflet 等版本全部保留，装好依赖后可对比；报告逐章标明两套口径的差异。
- **综合项目**（4 个，`meta-*`）：把不同练习的算法抽出来串成数据流，从数据到可逛展厅与报告，全部已实际跑通——红楼梦 6 步、诗人行旅 6 步、新闻舆情 8 步、文物生命史 5 步，共 25 步调用链贯通，均零第三方依赖。
- **`common/`**：五维评分量表、工具速查表、依赖清单、`viz.py`（纯标准库 SVG/PNG 图表与 KMeans）。
- **离线化**：所有 HTML 产出物内联 SVG/JS，不请求 CDN 或地图瓦片；图表输出 SVG，中文正常。

## 运行验证（当前环境，全部 PASS）

```bash
cd ch02-text-mining && python 2a_text_mining_lite.py && python 2b_dialog_network.py
cd ch03-corpus && python 3a_collocation_lite.py && python 3b_dependency_tree_lite.py
cd ch04-literature && python 4a_topic_clusters_lite.py && python 4b_sentiment_lite.py
cd ch05-geo && python 5a_poet_map_lite.py && python 5b_offline_map.py
cd ch06-philosophy && python 6a_knowledge_graph_lite.py
cd ch07-music && python 7a_spectrogram_lite.py && python 7b_music_network_lite.py
cd ch08-news && python 8a_news_crawler.py --offline && python 8b_news_summary.py
cd ch09-art && python 9a_style_clustering.py && python 9b_rotating_relic.py
cd ch10-history && python 10a_history_network.py && python 10b_ner.py
cd ch11-media && python 11a_recommender.py && python 11b_filter_bubble.py
cd ch12-metaverse && python 12a_virtual_gallery.py && python 12b_3d_scan.py
cd ch13-writing && python 13a_poem_workflow.py && python 13b_worldbuilding.py
cd ch14-ethics && python 14a_ai_detector.py && python 14b_privacy_audit.py
cd ch15-publishing && python 15a_latex_check.py && python 15b_bibtex_manager.py
cd meta-hongloumeng && python run_pipeline.py          # 综合项目一：红楼梦 6 步
cd meta-poet && python run_pipeline.py                 # 综合项目二：诗人行旅 6 步
cd meta-news && python run_pipeline.py                 # 综合项目三：新闻舆情 8 步
cd meta-relic && python run_pipeline.py                # 综合项目四：文物生命史 5 步
python platform/build_manifest.py                      # 重建平台清单（含 4 个综合项目）
```

HTML 产出物（`ch05-geo/output/trajectory_map.html`、`ch06-philosophy/output/philosophy_graph.html`、`ch09-art/output/virtual_gallery.html`、`relic_turntable.html`、`poem_comparison.html`、`worldview_coverage.html`、`privacy_report.html`、`bibliography.html`、`essay_preview.html`）与 SVG 图表可直接用浏览器打开，无需联网。

## 实现顺序建议（先易后难）

- **第一批**：`ch02`、`ch04`、`ch10`（纯 Python，无 GUI）
- **第二批**：`ch05`、`ch09`、`ch12`（需装 GUI / 框架）
- **第三批**：`ch08`、`ch11`、`ch13`（涉及 LLM / 网络爬虫）
- **综合项目**：跨章小组作业
