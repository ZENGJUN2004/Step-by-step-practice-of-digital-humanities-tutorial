# 第 2 章 数字人文研究的新范式 · 练习

本章对应教材 2.4 文本挖掘、2.5 网络化、2.6 数据库化。
用"文本挖掘 + 词云 + 社交网络"作为入门动手项目，建立数字人文方法的基本手感。

## 练习 2-A  文本挖掘入门：词云 + TF-IDF

- **对应内容**：2.4 文本挖掘、2.6 数据库化
- **工具**：Python（jieba、wordcloud、pandas、sklearn）、Jupyter
- **难度**：基础（30 分钟）

### 目标

对一部公开领域小说（默认《红楼梦》前 80 回）做：
1. 分词 + 停用词过滤
2. 生成词云图
3. 统计 Top-50 高频词
4. 用 TF-IDF 比较前 40 回与后 40 回的词汇漂移

### 产出物

- `output/top50.csv`（高频词表）
- `output/feature_drift.csv`（前后 40 回特征词对比）
- `output/word_freq.svg` / `output/drift.svg`（零依赖图表）
- `output/wordcloud.png`（仅原脚本、装齐依赖时生成）
- 分析小结写在 `report.md`

### 运行

```bash
# 零依赖路径（推荐，当前环境可直接运行）
python data/generate_sample.py          # 首次运行：生成 80 回模拟语料
python 2a_text_mining_lite.py

# 原路径（需 jieba/wordcloud/pandas/scikit-learn，见 ../common/requirements.txt）
python 2a_text_mining.py --corpus data/hongloumeng_sample.txt
```

### 数据说明

- 默认使用 `data/hongloumeng_sample.txt`——**模拟语料**，非《红楼梦》原文，详见 `data/README.md`
- 可替换为任意公开领域 txt，需 UTF-8 编码；换语料后报告中的数字须重算

## 练习 2-B  红楼梦对话网络

- **对应内容**：2.5 网络化
- **工具**：Python（networkx、matplotlib）、Jupyter
- **难度**：基础（45 分钟）

### 目标

用公开的《红楼梦》人物对话语料，计算人物对话次数，画出对话网络图。

### 产出物

- `output/dialog_network.svg`（无 matplotlib）或 `dialog_network.png`
- `output/degree_top10.csv`（加权度数 Top-10）
- 分析写在 `report.md`

### 运行

```bash
python 2b_dialog_network.py
```

脚本只需 `networkx`；无 matplotlib 时自动用 SVG 出图。对话数据为脚本内置的 18 节点示例，非真实抽取。

## 评分

见 `../common/rubric.md`。
