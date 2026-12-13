# 《数字人文教程》步步练 · Step-by-Step Practice of Digital Humanities Tutorial

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/downloads/)
[![Status](https://img.shields.io/badge/Status-Complete-brightgreen)](#完成状态)
[![Practice](https://img.shields.io/badge/Practices-27-orange)](#目录)
[![Meta](https://img.shields.io/badge/Meta%20Projects-4-purple)](#目录)
[![Offline](https://img.shields.io/badge/Offline-Ready-important)](#使用方式)

与教材《数字人文教程》第 2–15 章配套的 **100% 可复现** 练习项目。每项练习强调**真实操作、零门槛、可视化展示**，30 分钟内可跑出第一版结果。

</div>

---

## ✨ 核心亮点

- **14 章 · 27 项练习** — 覆盖文本挖掘、语料库、主题建模、知识图谱、GIS、音乐信息检索、艺术风格聚类、NER、推荐系统、元宇宙、LLM 创作、AI 检测、LaTeX 出版等
- **4 个综合项目** — 把不同练习的算法串成端到端数据流，含可交互展厅与研究报告
- **零依赖脚本** — 每章都有 `*_lite.py`，只用 Python 标准库即可运行；原版工具脚本（jieba / spaCy / gensim / librosa / D3 / Leaflet 等）保留供对比
- **交互式学习平台** — `platform/index.html`（双击即开，无需联网）：步骤实验室 + 综合项目 + 217 个产出物画廊
- **全离线化** — 所有 HTML 产出物内联 SVG/JS，不请求 CDN 或地图瓦片

## 🚀 快速开始

```bash
# 克隆仓库
git clone https://github.com/ZENGJUN2004/Step-by-step-practice-of-digital-humanities-tutorial.git
cd Step-by-step-practice-of-digital-humanities-tutorial

# 环境要求：Python 3.10+
python --version

# 运行任意一个零依赖脚本（示例：文本挖掘入门）
cd ch02-text-mining
python 2a_text_mining_lite.py

# 或者打开交互式学习平台
# 双击 platform/index.html
```

全部 27 个零依赖脚本已验证通过，详见下方 [运行验证](#运行验证当前环境全部-pass)。

## 📚 目录

| 模块 | 子目录 | 练习内容 |
|------|--------|----------|
| 第 2 章 文本挖掘 | `ch02-text-mining/` | 文本挖掘入门 · 红楼梦对话网络 |
| 第 3 章 语言学 | `ch03-corpus/` | 语料库搭配词 · spaCy 依存树 |
| 第 4 章 文学 | `ch04-literature/` | LDA 主题建模 · 情感曲线 |
| 第 5 章 地理 | `ch05-geo/` | 唐代诗人地图 · Leaflet 轨迹图 |
| 第 6 章 哲学 | `ch06-philosophy/` | 哲学概念知识图谱 |
| 第 7 章 音乐 | `ch07-music/` | librosa 频谱聚类 · 音乐合作网络 |
| 第 8 章 新闻 | `ch08-news/` | 新闻爬虫 · 自动摘要分类 |
| 第 9 章 艺术 | `ch09-art/` | ResNet 绘画分类 · 3D 文物重建 |
| 第 10 章 历史 | `ch10-history/` | CBDB 爬虫网络 · HanLP NER |
| 第 11 章 传播 | `ch11-media/` | 协同过滤推荐 · 信息茧房可视化 |
| 第 12 章 元宇宙 | `ch12-metaverse/` | Three.js 虚拟展厅 · 3D 扫描 |
| 第 13 章 文艺创作 | `ch13-writing/` | LLM 诗歌 · LLM 小说世界观 |
| 第 14 章 伦理 | `ch14-ethics/` | AI 文本检测 · 数据隐私审查 |
| 第 15 章 出版 | `ch15-publishing/` | LaTeX 排版 · BibTeX 管理 |
| **综合项目一** | `meta-hongloumeng/` | 《红楼梦》全景档案（6 步数据流） |
| **综合项目二** | `meta-poet/` | 唐代诗人数字行旅（6 步数据流） |
| **综合项目三** | `meta-news/` | 新闻舆情全链条（8 步数据流） |
| **综合项目四** | `meta-relic/` | 文物数字生命史（5 步数据流） |
| **公共资源** | `common/` | 评分量表 · 工具速查表 · 通用可视化库 |
| **学习平台** | `platform/` | 交互式步骤实验室 + 综合项目视图 |

## 🎛️ 学习平台

打开 `platform/index.html`（双击即可，无需服务器/联网）：

- **步骤实验室**：把 27 项练习拆成 81 步，每步展示「输入 → 工具 → 输出」，支持单步推进与自动播放，图表由浏览器现场绘制
- **综合项目视图**：4 个跨章数据流，标签切换，每个项目含数据到展厅的完整链路
- **产出物画廊**：217 个 SVG / HTML / CSV 产出物一键浏览
- **评分量表**：五维评分体系（见 `common/rubric.md`）

## 📖 使用方式

1. **每个练习独立**：每个子目录有 `README.md` 说明 + 可运行代码 + 样例数据 + 产出物 + 报告
2. **环境准备**：Python 3.10+，详见 `common/requirements.txt`
3. **默认入口**：每章的 `*_lite.py` 或离线脚本，纯标准库可运行
4. **进阶对比**：原版工具脚本（jieba / spaCy / gensim / librosa 等）保留，装好依赖后可对比两套口径
5. **课堂展示**：所有产出物（SVG / 离线 HTML / CSV）直接用浏览器打开，无 CDN / 瓦片依赖

## 🔁 目录编号与教材章节的对应

练习编号（2–15）沿用设计方案，**不等于**教材章号：

| 练习编号 | 对应教材内容 |
|----------|--------------|
| 第 2 章 文本挖掘 | 第 15 章第二节 · 第 3 章可视化分析 |
| 第 3 章 语言 | 第 7 章 数字人文与语言 |
| 第 4 章 文学 | 第 8 章 数字人文与文学 |
| 第 5 章 地理 | 第 10 章第三节 历史地理分析 |
| 第 6 章 哲学 | 第 1 章 数字人文发展概况 |
| 第 7 章 音乐 | 第 13 章第二节 AI 生成音乐 |
| 第 8 章 新闻 | 第 11 章 · 第 14 章第三节 |
| 第 9 章 艺术 | 第 9 章 数字人文与艺术 |
| 第 10 章 历史 | 第 10 章 数字人文与历史研究 |
| 第 11 章 传播 | 第 11 章第二节 个性化推荐 |
| 第 12 章 元宇宙 | 第 12 章 "元宇宙"想象 |
| 第 13 章 文艺创作 | 第 13 章 数字人文与文艺创作 |
| 第 14 章 伦理 | 第 14 章 数字人文的伦理问题 |
| 第 15 章 出版 | 第 14 章第三节 · 第 15 章未来展望 |

## ✅ 完成状态

- **第 2–15 章**：14 章 26 个练习全部齐备（README / 脚本 / 样例数据 / 产出物 / 报告）
- **原版工具脚本**：jieba / spaCy / gensim / librosa / D3 / Leaflet 等版本全部保留
- **综合项目**：4 个 `meta-*` 项目已跑通——红楼梦 6 步、诗人行旅 6 步、新闻舆情 8 步、文物生命史 5 步，共 25 步调用链贯通
- **离线化**：所有 HTML 内联 SVG/JS，图表输出 SVG，中文正常

## 🧪 运行验证（全部 PASS）

```bash
# 第 2–15 章
cd ch02-text-mining   && python 2a_text_mining_lite.py     && python 2b_dialog_network.py
cd ch03-corpus        && python 3a_collocation_lite.py     && python 3b_dependency_tree_lite.py
cd ch04-literature    && python 4a_topic_clusters_lite.py   && python 4b_sentiment_lite.py
cd ch05-geo           && python 5a_poet_map_lite.py        && python 5b_offline_map.py
cd ch06-philosophy    && python 6a_knowledge_graph_lite.py
cd ch07-music         && python 7a_spectrogram_lite.py     && python 7b_music_network_lite.py
cd ch08-news          && python 8a_news_crawler.py --offline && python 8b_news_summary.py
cd ch09-art           && python 9a_style_clustering.py      && python 9b_rotating_relic.py
cd ch10-history       && python 10a_history_network.py      && python 10b_ner.py
cd ch11-media         && python 11a_recommender.py          && python 11b_filter_bubble.py
cd ch12-metaverse     && python 12a_virtual_gallery.py      && python 12b_3d_scan.py
cd ch13-writing       && python 13a_poem_workflow.py        && python 13b_worldbuilding.py
cd ch14-ethics        && python 14a_ai_detector.py          && python 14b_privacy_audit.py
cd ch15-publishing    && python 15a_latex_check.py          && python 15b_bibtex_manager.py

# 综合项目
cd meta-hongloumeng   && python run_pipeline.py   # 红楼梦全景
cd meta-poet          && python run_pipeline.py   # 诗人行旅
cd meta-news          && python run_pipeline.py   # 新闻舆情
cd meta-relic         && python run_pipeline.py   # 文物生命史

# 重建平台清单
python platform/build_manifest.py
```

HTML 产出物（`trajectory_map.html`、`philosophy_graph.html`、`relic_turntable.html`、`privacy_report.html` 等）与 SVG 图表可直接用浏览器打开，无需联网。

## 🗺️ 实现顺序建议

- **第一批**：`ch02` · `ch04` · `ch10`（纯 Python，无 GUI）
- **第二批**：`ch05` · `ch09` · `ch12`（GUI / 框架类）
- **第三批**：`ch08` · `ch11` · `ch13`（LLM / 网络爬虫类）
- **综合项目**：跨章小组作业

## 📄 License

本项目配套《数字人文教程》使用，仅供教学与学习参考。
