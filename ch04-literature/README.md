# 第 4 章 文学量化 · 练习

本章对应教材 4.1 文学计量、4.2 主题模型、4.3 情感计算。
用"LDA 主题建模 + 情感曲线"作为入门动手项目，建立文学量化方法的基本手感。

## 练习 4-A  主题建模与聚类

- **对应内容**：4.2 主题模型、4.3 文学量化
- **工具**：默认离线版 `4a_topic_clusters_lite.py`（TF-IDF + KMeans，零依赖）；原版 `4a_lda_topics.py` 用 gensim LDA
- **难度**：基础（30 分钟）

### 目标

对现代诗语料（北岛、舒婷、顾城，31 首）做：
1. 提取人工确认的二字词，去停用词
2. 计算 TF-IDF 并按余弦相似度做 KMeans 聚类（5 簇）
3. 输出每簇 Top-20 词与成员诗
4. 画主题雷达图（SVG）

> 离线版是**主题聚类**，不是概率主题模型 LDA。它回答"哪些诗共享词汇特征"，
> 不给出"每首诗属于各主题的概率分布"。原版脚本保留，装好依赖后可对比。

### 产出物

- `output/topic_clusters.json`（主题词表与成员）
- `output/topic_words.csv` / `output/cluster_members.csv`
- `output/topic_radar.svg`（雷达图）
- 一段分析小结（写在 `report.md`）

### 运行

```bash
# 离线版（推荐）
python 4a_topic_clusters_lite.py --num-topics 5

# 原版（需 pip install gensim jieba matplotlib）
python 4a_lda_topics.py
```

### 数据说明

- 默认使用 `data/sample_poems.txt`（约 30 首现代诗）
- 格式：每首以 `【作者《诗名》（年份）】` 开头
- 可替换为任意现代诗语料，保持相同格式

### 可选进阶

- 用 sklearn 的 `LatentDirichletAllocation` 替代 gensim
- 增加主题数（`--num-topics 8`），观察主题是否更细
- 用 `gensim.models.HdpModel` 做非参数 LDA

## 练习 4-B  情感曲线

- **对应内容**：4.4 情感计算、4.5 小说量化
- **工具**：默认离线版 `4b_sentiment_lite.py`（情感词典，零依赖）；原版 `4b_sentiment_curve.py` 用 SnowNLP
- **难度**：基础（30 分钟）

### 目标

对《白鹿原》（节选，10 章）做：
1. 按章切分
2. 情感词典逐章打分（0-1），记录命中词作为依据
3. 画逐章情感曲线（SVG）
4. 分析情感起伏与情节的对应关系

### 产出物

- `output/sentiment_curve.svg`（情感曲线图）
- `output/sentiment_scores.csv`（分数与命中词）
- 一段分析小结（写在 `report.md`）

### 运行

```bash
# 离线版（推荐）
python 4b_sentiment_lite.py

# 原版（需 pip install snownlp jieba matplotlib）
python 4b_sentiment_curve.py
```

### 数据说明

- 默认使用 `data/sample_novel.txt`（《白鹿原》节选，10 章）
- 每章以"第X章"开头
- 可替换为任意现代小说 txt，需 UTF-8 编码，保持"第X章"格式

### 方法边界

离线版用内置情感词典统计命中次数，分数只用于**同一部作品内部的章节比较**。
命中词少的章节（如第八章只有 1 个命中词）分数会极端，需回看原文再解释。
正式研究请用 SnowNLP 等统计模型，并做人工校验。

## 评分

见 `../common/rubric.md`。
