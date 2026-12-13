# 《数字人文教程》步步练

> 与曾军教授主编《数字人文教程》第 2–15 章配套的 **100% 可复现、零门槛、全离线** 练习项目。
> 每项练习强调"真实操作、可复现、可展示"，30 分钟内可跑出第一版结果，即开即看。

---

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/downloads/)
[![Status](https://img.shields.io/badge/Status-Complete-brightgreen)](#status)
[![Practices](https://img.shields.io/badge/Practices-27-orange)](#chapters)
[![Meta](https://img.shields.io/badge/Meta%20Projects-4-purple)](#meta-projects)
[![Offline](https://img.shields.io/badge/Offline-Ready-important)](#offline)

**仓库地址**：`https://github.com/ZENGJUN2004/Step-by-step-practice-of-digital-humanities-tutorial`

</div>

---

## 目录

- [一、项目定位与设计理念](#design-principles)
- [二、快速开始](#quick-start)
- [三、各章练习详表](#chapters)
  - [第 2 章 · 文本挖掘与网络化](#ch2)
  - [第 3 章 · 语料库与语言学分析](#ch3)
  - [第 4 章 · 文学量化](#ch4)
  - [第 5 章 · 地理人文](#ch5)
  - [第 6 章 · 哲学知识图谱](#ch6)
  - [第 7 章 · 音乐人文](#ch7)
  - [第 8 章 · 新闻传播分析](#ch8)
  - [第 9 章 · 艺术风格与三维重建](#ch9)
  - [第 10 章 · 历史人物与史料 NER](#ch10)
  - [第 11 章 · 推荐系统与信息茧房](#ch11)
  - [第 12 章 · 元宇宙虚拟展厅](#ch12)
  - [第 13 章 · LLM 辅助文艺创作](#ch13)
  - [第 14 章 · AI 检测与隐私审查](#ch14)
  - [第 15 章 · LaTeX 排版与 BibTeX](#ch15)
- [四、综合项目](#meta-projects)
  - [综合项目一 · 《红楼梦》数字人文全景档案](#meta-hongloumeng)
  - [综合项目二 · 唐代诗人数字行旅](#meta-poet)
  - [综合项目三 · 新闻舆情全链条分析](#meta-news)
  - [综合项目四 · 文物数字生命史](#meta-relic)
- [五、交互式学习平台](#platform)
- [六、目录编号与教材章节的对应关系](#mapping)
- [七、通用评分量表（Rubric）](#rubric)
- [八、完成状态](#status)
- [九、运行验证命令全集](#run-commands)
- [十、离线化策略](#offline)
- [十一、实现顺序建议](#order)
- [十二、目录结构总览](#structure)
- [十三、数据来源与授权说明](#data-source)
- [十四、License](#license)

---

<a id="design-principles"></a>
## 一、项目定位与设计理念

### 为什么做这个项目？

传统数字人文教学面临三重门槛：
1. **依赖地狱**：jieba / spaCy / gensim / librosa / D3 / Leaflet / Three.js……装齐一套环境可能就花掉一个下午；
2. **数据焦虑**：学生找不到合适的语料，或真实数据动辄数百 MB / 需要付费 API；
3. **方法与展示脱节**：脚本跑完出一堆 CSV，不会画图、不会讲故事，结果只是"有个数字"。

本项目的解法——

| 设计原则 | 落地方式 |
|----------|----------|
| **零依赖起步** | 每章提供一个 `*_lite.py`，只用 Python 标准库即可跑通全流程 |
| **一套脚本，两种口径** | 原版工具脚本（jieba / spaCy / gensim 等）全部保留，装好依赖后可对比 |
| **真实产出物即结果** | SVG 图表 + 离线 HTML + CSV + 报告，直接用浏览器打开即可展示 |
| **方法论边界透明** | 所有模拟语料、合成数据、教学设定均在 README 中标明"非原文 / 非考据" |
| **综合训练串流程** | 4 个 `meta-*` 项目把跨章算法串成端到端数据流，从原始数据到可交互展厅 |

### 适用对象

- 修读《数字人文教程》的本科生 / 研究生
- 对数字人文方法感兴趣的文学、历史、传播学、音乐、艺术学研究者
- 想快速做出可展示 Demo 的 LLM 应用开发者

---

<a id="quick-start"></a>
## 二、快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/ZENGJUN2004/Step-by-step-practice-of-digital-humanities-tutorial.git
cd Step-by-step-practice-of-digital-humanities-tutorial

# 2. 确认 Python 版本（要求 3.10+）
python --version

# 3. 跑第一个练习（零依赖，30 秒出结果）
cd ch02-text-mining
python data/generate_sample.py          # 生成模拟语料（首次运行）
python 2a_text_mining_lite.py           # 文本挖掘：高频词 + 词汇漂移

# 4. 打开产出物看结果
# Windows: start output\word_freq.svg
# macOS:   open output/word_freq.svg

# 5. 或者直接打开交互式学习平台（双击即可）
# 👉 platform/index.html
```

### 依赖清单（可选安装）

所有 `*_lite.py` 零依赖即可运行。如需跑原版脚本或进阶练习：

```bash
pip install -r common/requirements.txt
```

清单包含：`jieba, wordcloud, pandas, scikit-learn, networkx, matplotlib, spaCy, gensim, librosa, soundfile, numpy` 等。

---

<a id="chapters"></a>
## 三、各章练习详表

<a id="ch2"></a>
### 第 2 章 · 文本挖掘与网络化

**对应教材内容**：第 15 章第二节"数字人文研究新范式的基本特征"、第 3 章"可视化分析技术"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 2-A 文本挖掘入门 | `2a_text_mining_lite.py` / `2a_text_mining.py` | ⭐ 基础 | `python 2a_text_mining_lite.py` |
| 2-B 红楼梦对话网络 | `2b_dialog_network.py` | ⭐ 基础 | `python 2b_dialog_network.py` |

**练习 2-A · 词云 + TF-IDF 词汇漂移**

对《红楼梦》前 80 回（模拟语料）做分词 → 停用词过滤 → Top-50 高频词统计 → 前后 40 回 TF-IDF 词汇漂移对比。产出：
- `output/top50.csv`（高频词表）
- `output/feature_drift.csv`（词汇漂移矩阵）
- `output/word_freq.svg` / `output/drift.svg`

**练习 2-B · 对话网络图**

基于 18 位主要人物的对话共现数据，构建无向加权图，计算加权度数 Top-10。产出：
- `output/dialog_network.svg`（对话网络可视化）
- `output/degree_top10.csv`

> ⚠️ 对话数据为脚本内置示例，非从原文抽取；模拟语料详见 `data/hongloumeng_sample.txt`。

---

<a id="ch3"></a>
### 第 3 章 · 语料库与语言学分析

**对应教材内容**：第 7 章"数字人文与语言"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 3-A 语料库搭配词 | `3a_collocation_lite.py` / `3a_collocation.py` | ⭐ 基础 | `python 3a_collocation_lite.py` |
| 3-B spaCy 依存树 | `3b_dependency_tree_lite.py` / `3b_dependency_tree.py` | ⭐⭐ 进阶 | `python 3b_dependency_tree_lite.py` |

**练习 3-A · 搭配词提取与 MI 值**

对自定义语料分别提取"母亲""雨"的搭配词窗口（±3 字），计算频次、PMI 值，画搭配词云图。产出：
- `output/collocations_母亲.csv` / `collocations_雨.csv`
- `output/collocations_母亲_count.svg` / `collocations_雨_count.svg`
- `output/collocations_母亲_mi.svg` / `collocations_雨_mi.svg`

**练习 3-B · 依存句法树**

解析句子的依存关系，输出 HTML 格式可视化依存树。原版用 spaCy，零依赖版用规则+词典模拟。产出：
- `output/dep_tree.html`（浏览器打开即可看依存树）
- `output/dependency_edges.csv`

---

<a id="ch4"></a>
### 第 4 章 · 文学量化

**对应教材内容**：第 8 章"数字人文与文学"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 4-A LDA 主题建模 | `4a_topic_clusters_lite.py` / `4a_lda_topics.py` | ⭐⭐ 进阶 | `python 4a_topic_clusters_lite.py` |
| 4-B 情感曲线 | `4b_sentiment_lite.py` / `4b_sentiment_curve.py` | ⭐ 基础 | `python 4b_sentiment_lite.py` |

**练习 4-A · 主题建模 + KMeans 聚类**

对样例诗文集做分词 → 词袋 → TF-IDF → KMeans 聚类（k=5），提取每个簇的代表词，画主题雷达图。原版用 gensim LDA。产出：
- `output/topic_clusters.json`（聚类结果）
- `output/topic_words.csv`（各簇代表词）
- `output/cluster_members.csv`（各文档归属）
- `output/topic_radar.svg`（主题雷达图）

**练习 4-B · 章节级情感曲线**

基于情感词典的逐章打分，画出情感走向曲线，标注章节标签。产出：
- `output/sentiment_scores.csv` / `sentiment_chapter_labels.csv`
- `output/sentiment_curve.svg`（情感曲线图）

---

<a id="ch5"></a>
### 第 5 章 · 地理人文

**对应教材内容**：第 10 章第三节"历史地理分析"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 5-A 唐代诗人出生地地图 | `5a_poet_map_lite.py` / `5a_poet_map.py` | ⭐ 基础 | `python 5a_poet_map_lite.py` |
| 5-B Leaflet 轨迹图 | `5b_offline_map.py` / `5b_leaflet_map.html` | ⭐⭐ 进阶 | `python 5b_offline_map.py` |

**练习 5-A · 唐代诗人出生地分布图**

读取 36 位唐代诗人的籍贯坐标，生成 SVG 分布图（节点大小=该籍贯诗人数量），也可导入 QGIS。产出：
- `output/poet_map.svg` / `poet_birthplaces.geojson` / `poet_coordinates.csv`

**练习 5-B · 诗人行旅轨迹地图**

读取某位诗人（示例为杜甫）的行迹点序列，生成纯离线 HTML 轨迹地图（SVG 画布实现，无 Leaflet / 无 CDN / 无瓦片）。产出：
- `output/trajectory_map.html`（浏览器直接打开）
- `output/trajectory_points.csv`

---

<a id="ch6"></a>
### 第 6 章 · 哲学知识图谱

**对应教材内容**：第 1 章"数字人文发展概况"（教材无独立哲学章，知识图谱作为方法练习）

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 6-A 哲学概念知识图谱 | `6a_knowledge_graph_lite.py` / `6a_philosophy_graph.html` | ⭐⭐ 进阶 | `python 6a_knowledge_graph_lite.py` |

对 20 个中西哲学概念（如"存在""实体""本质""自由""辩证"等）构建概念关联图谱，计算度数 / PageRank，生成可交互 HTML 知识图谱。产出：
- `output/philosophy_graph.html`（力导向图，鼠标悬停看概念关联）
- `output/concept_degrees.csv`

数据来自 `data/concepts.json`（20 个概念 + 30 条边）。

---

<a id="ch7"></a>
### 第 7 章 · 音乐人文

**对应教材内容**：第 13 章第二节"AI 生成音乐"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 7-A 频谱聚类与风格分类 | `7a_spectrogram_lite.py` / `7a_spectrogram_clustering.py` | ⭐⭐ 进阶 | `python 7a_spectrogram_lite.py` |
| 7-B 音乐合作网络 | `7b_music_network_lite.py` / `7b_music_network.py` | ⭐ 基础 | `python 7b_music_network_lite.py` |

**练习 7-A · 音频特征提取 + KMeans 聚类**

零依赖版用 Goertzel 算法对合成信号提取 32 频带能量 → 10 个音频特征 → KMeans(k=5) 聚类 → 画 5 张频谱图 + 特征散点图。原版用 librosa 可处理真实音频文件。产出：
- `output/audio_features.csv`（10 维特征表）
- `output/spectrum_<genre>.svg`（5 张频谱图：classical / electronic / folk / jazz / rock）
- `output/feature_scatter_cluster.svg` / `feature_scatter_genre.svg`
- `output/confusion_matrix.csv`（聚类 vs 标签对比）

> ⚠️ 零依赖版验证的是**流程**而非真实音乐分类——标签来自合成参数。原版装好 librosa 后可做真实音频。

**练习 7-B · 爵士作曲家合作网络**

读取 20 位爵士作曲家的 20 条合作边（`data/collaborations.csv`），建图 → 纯 Python PageRank → 画合作网络图。产出：
- `output/music_network.svg`（红色节点 = PageRank Top-5）
- `output/pagerank_top_lite.csv`

---

<a id="ch8"></a>
### 第 8 章 · 新闻传播分析

**对应教材内容**：第 11 章"数字人文与传播"、第 14 章第三节"数字出版的现实挑战"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 8-A 新闻爬虫 | `8a_news_crawler.py` | ⭐⭐ 进阶 | `python 8a_news_crawler.py --offline` |
| 8-B 自动摘要与分类 | `8b_news_summary.py` | ⭐⭐ 进阶 | `python 8b_news_summary.py` |

**练习 8-A · 新闻采集**

支持两种模式：`--offline` 用内置样例数据直接演示；联网模式可抓取指定新闻源。产出：
- `output/news_titles.csv`（标题列表）
- `output/daily_count.svg`（日发文量柱状图）
- `output/daily_count.png`

**练习 8-B · 新闻摘要 + 自动分类**

对采集到的新闻做 TextRank 式摘要，再用 TF-IDF + 朴素贝叶斯做五分类（政治 / 科技 / 财经 / 体育 / 文化）。产出：
- `output/summary_table.csv`（标题 → 摘要 → 分类）
- `output/confusion_matrix.svg`（分类混淆矩阵）

---

<a id="ch9"></a>
### 第 9 章 · 艺术风格与三维重建

**对应教材内容**：第 9 章"数字人文与艺术"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 9-A 绘画风格聚类 | `9a_style_clustering.py` | ⭐⭐ 进阶 | `python 9a_style_clustering.py` |
| 9-B 三维文物转台 | `9b_rotating_relic.py` | ⭐⭐ 进阶 | `python 9b_rotating_relic.py` |

**练习 9-A · 绘画特征提取 + 风格聚类**

对 4 位画家（徐悲鸿 / 梵高 / 莫奈 / 齐白石）各 6 张图，提取颜色直方图 + GLCM 纹理特征 → KMeans 聚类 → PCA 降维可视化。产出：
- `output/features.csv` / `cluster_result.csv` / `confusion_matrix.csv`
- `output/cluster_scatter.svg`
- `output/samples/<画家>_XX.png`（24 张样例图）

**练习 9-B · 虚拟文物三维展示**

生成 12 帧文物旋转视角 SVG → 组接成可交互 HTML 转台（拖动 / 点击翻页），同时导出 `.obj` 网格文件。产出：
- `output/relic_turntable.html`（浏览器打开，可拖动文物旋转）
- `output/relic_frames/frame_01~12.svg`
- `output/relic_mesh.obj`

---

<a id="ch10"></a>
### 第 10 章 · 历史人物与史料 NER

**对应教材内容**：第 10 章"数字人文与历史研究"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 10-A 历史人物关系网络 | `10a_history_network.py` | ⭐ 基础 | `python 10a_history_network.py` |
| 10-B 历史文本 NER | `10b_ner.py` | ⭐⭐ 进阶 | `python 10b_ner.py` |

**练习 10-A · 宋代词人关系网络**

基于 30 位宋代词人 + 33 条教学设定关系边，建图 → PageRank → 画网络图。产出：
- `output/pagerank_top10.csv`
- `output/relation_network.svg`

> ⚠️ 人物取自宋代，但关系为教学设定，非史料考据。

**练习 10-B · 基于词典+规则的史料实体抽取**

用词典 + 上下文规则对仿史书语体文本做实体识别（人名 / 地名 / 官职 / 年号），故意漏掉 3 个未登录实体用于讨论方法边界。产出：
- `output/ner_result.csv`（实体位置、文本、类型）
- `output/annotated.txt`（带标注的阅读版）
- `output/evaluation.csv`（精确率 / 召回率 / F1，当前召回率 ~89.3%）

---

<a id="ch11"></a>
### 第 11 章 · 推荐系统与信息茧房

**对应教材内容**：第 11 章第二节"个性化推荐算法"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 11-A 协同过滤推荐 | `11a_recommender.py` | ⭐⭐ 进阶 | `python 11a_recommender.py` |
| 11-B 信息茧房可视化 | `11b_filter_bubble.py` | ⭐ 基础 | `python 11b_filter_bubble.py` |

**练习 11-A · 基于物品的协同过滤**

读取用户-物品评分矩阵 → 物品余弦相似度 → 为目标用户 Top-N 推荐 → 画物品相似度热图。产出：
- `output/recommendations.csv` / `item_similarity.csv`
- `output/evaluation.csv`（RMSE / MAE）

**练习 11-B · 兴趣漂移与茧房指数**

模拟用户在推荐系统下的兴趣演化：连续推荐只强化已有兴趣 → 兴趣多样性指数下降 → 茧房指数上升。产出：
- `output/interest_drift.svg`（兴趣漂移曲线）
- `output/diversity.svg`（多样性变化）
- `output/bubble_index.csv`（茧房指数）

---

<a id="ch12"></a>
### 第 12 章 · 元宇宙虚拟展厅

**对应教材内容**：第 12 章"数字人文与'元宇宙'想象"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 12-A Three.js 虚拟展厅 | `12a_virtual_gallery.py` | ⭐⭐ 进阶 | `python 12a_virtual_gallery.py` |
| 12-B 3D 文物扫描模拟 | `12b_3d_scan.py` | ⭐⭐ 进阶 | `python 12b_3d_scan.py` |

**练习 12-A · 纯 HTML 虚拟展厅**

生成一个离线 HTML 虚拟展厅（无需 Three.js，CSS 3D transform 实现），含 6 件展品、可交互浏览。产出：
- `output/virtual_gallery.html`

**练习 12-B · 3D 扫描模拟**

对虚拟文物从 12 个角度"拍照" → 生成接触式扫描拼贴图 + `.obj` 网格文件。产出：
- `output/scan_photos/photo_01~12.svg`
- `output/scan_contact_sheet.svg`
- `output/fragment_mesh.obj`

---

<a id="ch13"></a>
### 第 13 章 · LLM 辅助文艺创作

**对应教材内容**：第 13 章"数字人文与文艺创作"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 13-A LLM 诗歌工作流 | `13a_poem_workflow.py` | ⭐⭐ 进阶 | `python 13a_poem_workflow.py` |
| 13-B 小说世界观构建 | `13b_worldbuilding.py` | ⭐⭐ 进阶 | `python 13b_worldbuilding.py` |

**练习 13-A · 诗歌创作辅助**

内置完整 prompt 链：初稿生成 → 风格化改写 → 词汇多样性分析 → 终稿。产出：
- `data/poem_draft.md` → `data/poem_final.md`
- `output/poem_comparison.csv`（词汇多样性对比）
- `output/poem_comparison.html`（并排展示）

**练习 13-B · 世界观一致性检查**

读取小说第一章草稿 + 世界观设定文档 → 构建世界观覆盖矩阵 → 标注缺失项。产出：
- `output/worldview_coverage.csv`
- `output/worldview_coverage.html`（覆盖热力图）

---

<a id="ch14"></a>
### 第 14 章 · AI 检测与隐私审查

**对应教材内容**：第 14 章"数字人文的伦理问题"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 14-A AI 文本检测 | `14a_ai_detector.py` | ⭐⭐ 进阶 | `python 14a_ai_detector.py` |
| 14-B 数据隐私审查 | `14b_privacy_audit.py` | ⭐ 基础 | `python 14b_privacy_audit.py` |

**练习 14-A · AI vs 人类文本检测**

基于困惑度 + 词汇多样性 + 句长分布的简单启发式特征，对样本文本做 AI/人类二分类。产出：
- `output/detection_report.md`
- `output/detection_table.csv`
- `output/evaluation.csv`

**练习 14-B · APP 权限隐私审计**

读取 APP 权限清单 → 按敏感等级分类 → 生成隐私审计 HTML 报告。产出：
- `output/privacy_audit.csv`
- `output/privacy_summary.csv`
- `output/privacy_report.html`（浏览器打开，审计报告）
- `output/suggestions.md`（整改建议）

---

<a id="ch15"></a>
### 第 15 章 · LaTeX 排版与 BibTeX

**对应教材内容**：第 14 章第三节"数字出版的现实挑战"、第 15 章"数字人文的未来展望"

| 练习 | 文件 | 难度 | 运行方式 |
|------|------|------|----------|
| 15-A LaTeX 合规检查 | `15a_latex_check.py` | ⭐ 基础 | `python 15a_latex_check.py` |
| 15-B BibTeX 管理 | `15b_bibtex_manager.py` | ⭐⭐ 进阶 | `python 15b_bibtex_manager.py` |

**练习 15-A · LaTeX 文本检查清单**

对 `.tex` 文件做完整性检查（章节层级、图表引用、公式编号、参考文献交叉引用等）。产出：
- `output/latex_checklist.md`

**练习 15-B · BibTeX 条目管理**

解析 `.bib` 文件 → 统计条目类型分布 → 检查缺失字段 → 生成 HTML 文献目录。产出：
- `output/bib_stats.csv`
- `output/citation_check.csv`
- `output/bibliography.html`

---

<a id="meta-projects"></a>
## 四、综合项目

综合项目把多个章节的算法抽出来串成端到端数据流，从原始数据到可交互展厅 + 研究报告，体现数字人文"工具组合完成大项目"的核心逻辑。

<a id="meta-hongloumeng"></a>
### 综合项目一 · 《红楼梦》数字人文全景档案

**目录**：`meta-hongloumeng/` · **数据流**：6 步

```
语料 (corpus.txt)
  → [文本挖掘] 高频词 + 词汇漂移
  → [网络分析] 人物对话网络
  → [搭配词]   "黛玉""宝玉""贾母" 搭配词
  → [情感分析] 章节情感曲线
  → [知识图谱] 人物关系图谱
  → [展厅]     final_gallery.html（6 屏联展）
  → [报告]     report.md
```

**运行**：`cd meta-hongloumeng && python run_pipeline.py`

所有 6 步零第三方依赖，2 分钟内跑通。产出：
- `output/final_gallery.html`（六屏联动展厅）
- `output/metrics.json`（各阶段指标）
- `output/pipeline_log.json`（运行日志）

<a id="meta-poet"></a>
### 综合项目二 · 唐代诗人数字行旅

**目录**：`meta-poet/` · **数据流**：6 步

```
诗人表 + 轨迹 (poets.csv, trajectories.json)
  → [地理]     出生地分布 + 行旅轨迹
  → [主题建模] 诗歌主题聚类
  → [情感曲线] 逐首情感打分
  → [搭配词]   意象搭配
  → [展厅]     final_gallery.html
  → [报告]     report.md
```

<a id="meta-news"></a>
### 综合项目三 · 新闻舆情全链条分析

**目录**：`meta-news/` · **数据流**：8 步（最长）

```
新闻数据 (sample_news.csv)
  → [采集]     新闻条目列表
  → [分类]     五分类 + 混淆矩阵
  → [实体]     NER 人物/机构/地点
  → [图谱]     实体关系网络
  → [茧房]     多样性指数
  → [AI检测]   AI 写作概率分布
  → [展厅]     final_gallery.html
  → [报告]     report.md（含 BibTeX 检查）
```

<a id="meta-relic"></a>
### 综合项目四 · 文物数字生命史

**目录**：`meta-relic/` · **数据流**：5 步

```
文物计划 + 展品 (exhibit_plan.json, exhibits.json)
  → [扫描]     12 视角扫描 + 拼贴图
  → [转台]     可交互旋转 HTML + .obj 网格
  → [风格聚类] 特征提取 + KMeans
  → [展厅]     final_gallery.html
  → [图录]     catalog.html（含 BibTeX）
```

---

<a id="platform"></a>
## 五、交互式学习平台

**入口**：双击 `platform/index.html`（无需服务器、无需联网、无需 npm install）

### 功能模块

| 模块 | 说明 |
|------|------|
| **步骤实验室** | 把 27 项练习拆成 **81 步**，每步展示「输入 → 工具 → 输出」，点击执行即可看算法中间状态，支持单步推进 / 自动播放，图表由浏览器现场绘制 |
| **综合项目视图** | 4 个 `meta-*` 项目的完整数据流可视化，标签切换 |
| **产出物画廊** | 217 个 SVG / HTML / CSV 产出物一键预览 |
| **练习库** | 14 章目录导航 |
| **评分量表** | 内嵌五维评分体系 |

### 数据文件

| 文件 | 作用 |
|------|------|
| `platform/steps.js` | 核心 81 步定义 |
| `platform/steps-extra.js` | 综合项目步骤定义 |
| `platform/build_manifest.py` | 从各章 `output/` + `meta-*/output/` 自动生成产出物清单 |
| `platform/manifest.js` | 构建后的产出物清单（供画廊读取） |

### 更新产出物清单

跑完全部练习 / 综合项目后，重建画廊索引：

```bash
python platform/build_manifest.py
```

---

<a id="mapping"></a>
## 六、目录编号与教材章节的对应关系

练习编号沿用设计方案的 2–15 编号，**不等于**教材章号。

| 练习编号 | 对应教材内容 |
|----------|--------------|
| 第 2 章 文本挖掘 | 第 15 章第二节 · 第 3 章可视化分析技术 |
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

> 教材另有第 2 章"数字素养"、第 4 章"虚拟现实技术"、第 5 章"人工智能关键技术"、第 6 章"提示词工程技术"，方案未设独立练习，相关内容并入第 12–14 章。

---

<a id="rubric"></a>
## 七、通用评分量表（Rubric）

适用于全部练习项目，满分 100 分，五维打分：

| 维度 | 权重 | 评分要点 |
|------|------|----------|
| **完成度**（基础版全做完） | 30% | 产出物齐全，脚本能跑通，样例数据可复现 |
| **进阶 / 自主选题** | 20% | 完成进阶版，或替换为自选语料 / 数据并说明选择理由 |
| **产出物展示质量** | 20% | 图表可读（有标题、坐标、图例），报告结构清楚、结论有据 |
| **反思小结** | 20% | 说明方法边界、误差来源、可改进方向；不空谈体会 |
| **代码 / 数据可复现** | 10% | 有运行命令、依赖清单、数据来源与授权说明 |

### 分档描述

- **优秀（90–100）**：五个维度均衡，进阶版完成，反思能指出具体方法的适用边界
- **良好（75–89）**：基础版完整，产出物可读，反思有实质内容
- **合格（60–74）**：基础版基本完成，但产出物或反思偏薄
- **待改进（<60）**：产出物缺失，或无法复现

### 常见扣分情形

- 报告仍是"请填写"占位符 → 扣反思小结全部分值
- 图片无标题 / 坐标轴 → 扣展示质量 5–10 分
- 使用他人数据未注明来源与授权 → 扣可复现全部分值
- 抓取行为未遵守 robots.txt 或未限速 → 本项练习计 0 分

---

<a id="status"></a>
## 八、完成状态

| 类别 | 数量 | 状态 |
|------|------|------|
| 章节 | 14 章 | ✅ 全部齐备 |
| 分步练习 | 27 项 | ✅ 脚本 / 数据 / 产出物 / 报告 一应俱全 |
| 综合项目 | 4 个 | ✅ 跨章数据流跑通，展厅 + 报告齐 |
| 综合项目数据流步数 | 25 步 | ✅ 红楼梦 6 + 诗人 6 + 新闻 8 + 文物 5 |
| 零依赖脚本 | 27 个 | ✅ 全部在当前环境验证通过 |
| 原版工具脚本 | 27 个 | ✅ jieba / spaCy / gensim / librosa / D3 / Leaflet 等版本保留 |
| 学习平台 | 1 套 | ✅ 步骤实验室 + 综合项目 + 画廊 |
| 产出物总数 | 217 个 | ✅ SVG / HTML / CSV / PNG 等 |
| 评分量表 | 1 套 | ✅ 五维 Rubric + 分档 + 扣分规则 |

---

<a id="run-commands"></a>
## 九、运行验证命令全集

以下命令已在当前环境全部 PASS：

```bash
# ═══════════════════════════════════════════
# 第 2–15 章（27 个零依赖脚本）
# ═══════════════════════════════════════════

cd ch02-text-mining   && python data/generate_sample.py && python 2a_text_mining_lite.py   && python 2b_dialog_network.py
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

# ═══════════════════════════════════════════
# 综合项目（4 个，25 步数据流）
# ═══════════════════════════════════════════

cd meta-hongloumeng   && python run_pipeline.py   # 红楼梦全景（6 步）
cd meta-poet          && python run_pipeline.py   # 诗人行旅（6 步）
cd meta-news          && python run_pipeline.py   # 新闻舆情（8 步）
cd meta-relic         && python run_pipeline.py   # 文物生命史（5 步）

# ═══════════════════════════════════════════
# 平台索引重建
# ═══════════════════════════════════════════

python platform/build_manifest.py
```

跑完后，以下产出物可直接用浏览器打开（无需联网）：

```text
ch05-geo/output/trajectory_map.html      # 诗人行旅轨迹
ch06-philosophy/output/philosophy_graph.html   # 哲学概念图谱（可交互）
ch09-art/output/relic_turntable.html      # 文物三维转台（可拖动）
ch12-metaverse/output/virtual_gallery.html     # 虚拟展厅
ch13-writing/output/poem_comparison.html  # 诗歌对比
ch13-writing/output/worldview_coverage.html    # 世界观覆盖热力图
ch14-ethics/output/privacy_report.html     # 隐私审计报告
ch15-publishing/output/bibliography.html   # 文献目录
ch15-publishing/output/essay_preview.html  # LaTeX 预览
meta-*/output/final_gallery.html          # 综合展厅（4 个）
```

---

<a id="offline"></a>
## 十、离线化策略

所有 HTML 产出物**不请求任何 CDN 或地图瓦片**：

| 资源类型 | 实现方式 |
|----------|----------|
| 图表 | Python 直接输出 SVG 文件 |
| 网络图 | 零依赖版输出 SVG；平台端由浏览器 D3 绘制（脚本本地引入） |
| 地图 | SVG 画布绘制地形 / 坐标，不调 Leaflet / OpenStreetMap API |
| 3D 文物 | 12 帧 SVG + CSS transform 实现旋转，不依赖 Three.js |
| 知识图谱 | D3 force-directed graph（脚本本地引入） |
| 字体 / 图标 | 全部系统字体，零外链 |

因此，把整个仓库拷到 U 盘、离线电脑上也能完整运行和展示。

---

<a id="order"></a>
## 十一、实现顺序建议

按依赖复杂度和学习曲线排序：

| 批次 | 推荐章节 | 理由 |
|------|----------|------|
| **第一批** | `ch02` · `ch04` · `ch10` | 纯 Python 脚本，无 GUI / 无音频 / 无三维，跑通最快 |
| **第二批** | `ch05` · `ch09` · `ch12` | 涉及地理坐标 / 图像特征 / 三维展示，可视化成分重 |
| **第三批** | `ch08` · `ch11` · `ch13` | 涉及网络爬虫 / 推荐算法 / LLM 调用，需要联网或 API |
| **综合项目** | 跨章选做 | 学完基础练习后，组队完成一个 `meta-*` 项目 |

---

<a id="structure"></a>
## 十二、目录结构总览

```
《数字人文教程》步步练/
├── README.md                        # 本文件
├── .gitignore
│
├── ch02-text-mining/                # 第 2 章 文本挖掘
│   ├── 2a_text_mining_lite.py       # 零依赖版（推荐）
│   ├── 2a_text_mining.py            # 原版（jieba + sklearn）
│   ├── 2b_dialog_network.py
│   ├── README.md
│   ├── data/                        # 样例数据 + 生成脚本
│   └── output/                      # 产出物（SVG / CSV / PNG）
│
├── ch03-corpus/                     # 第 3 章 语料库
├── ch04-literature/                 # 第 4 章 文学量化
├── ch05-geo/                        # 第 5 章 地理人文
├── ch06-philosophy/                 # 第 6 章 哲学知识图谱
├── ch07-music/                      # 第 7 章 音乐人文
├── ch08-news/                       # 第 8 章 新闻传播
├── ch09-art/                        # 第 9 章 艺术风格
├── ch10-history/                    # 第 10 章 历史研究
├── ch11-media/                      # 第 11 章 传播
├── ch12-metaverse/                  # 第 12 章 元宇宙
├── ch13-writing/                    # 第 13 章 LLM 创作
├── ch14-ethics/                     # 第 14 章 伦理
├── ch15-publishing/                 # 第 15 章 出版
│
├── meta-hongloumeng/                # 综合项目一：红楼梦全景（6 步）
├── meta-poet/                       # 综合项目二：诗人行旅（6 步）
├── meta-news/                       # 综合项目三：新闻舆情（8 步）
├── meta-relic/                      # 综合项目四：文物生命史（5 步）
│
├── common/                          # 公共资源
│   ├── rubric.md                    # 五维评分量表
│   ├── tools.md                     # 工具速查表
│   ├── viz.py                       # 纯标准库 SVG/PNG 图表 + KMeans
│   └── requirements.txt             # 可选依赖清单
│
├── platform/                        # 交互式学习平台
│   ├── index.html                   # ← 双击打开
│   ├── steps.js                     # 81 步步骤定义
│   ├── steps-extra.js               # 综合项目步骤
│   ├── build_manifest.py            # 产出物清单生成器
│   ├── app.js / lab.js / styles.css
│   └── README.md
│
├── pptx-assets/                     # PPT 配图
├── 练习项目设计方案.md
└── 数字人文教程-排版文件.docx.md
```

---

<a id="data-source"></a>
## 十三、数据来源与授权说明

> ⚠️ 教学项目，方法论边界透明。所有模拟 / 合成数据均在各子目录 README 中标明。

| 数据类型 | 来源 | 说明 |
|----------|------|------|
| 《红楼梦》模拟语料 | 教学合成 | 非原文，用于演示分词 / TF-IDF 流程 |
| 对话网络数据 | 脚本内置 | 18 节点示例，非从原文抽取 |
| 唐代诗人籍贯 | `ch05-geo/data/poets.csv` | 36 位诗人公开籍贯坐标 |
| 宋代词人关系 | `ch10-history/data/relations.csv` | 30 位词人，关系为教学设定 |
| 清史稿模拟文本 | 教学合成 | 仿史书语体，非原文 |
| 爵士作曲家合作 | `ch07-music/data/collaborations.csv` | 公开合作关系数据 |
| 新闻样例数据 | `ch08-news/data/sample_news.csv` | 公开领域新闻条目 |
| 绘画样例（徐悲鸿等） | `ch09-art/output/samples/` | 教学用样本图 |
| 文物三维模型 | 脚本生成 | 虚拟教学模型，非真实文物扫描 |
| 哲学概念图谱 | `ch06-philosophy/data/concepts.json` | 20 个概念 + 30 条教学关联 |
| APP 权限清单 | `ch14-ethics/data/app_permissions.csv` | 公开权限列表 |
| LaTeX 样例 | `ch15-publishing/data/essay.tex` | 教学示例 |
| BibTeX 样例 | `ch15-publishing/data/references.bib` | 教学示例 |

如需替换为真实数据：各章节 `data/` 目录的 README 都说明了数据格式要求与获取方法。

---

<a id="license"></a>
## 十四、License

本项目配套《数字人文教程》使用，仅供教学与学习参考。

- 代码部分：MIT License
- 数据部分：各 `data/README.md` 中已注明来源
- 文档部分：CC BY-NC-SA 4.0

---

*《数字人文教程》步步练 · 让数字人文方法不再遥远*
