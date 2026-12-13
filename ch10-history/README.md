# 第 10 章 数字人文与历史研究 · 练习

对应教材 10.1 数字史学概述、10.2 历史人物分析、10.3 历史地理分析。
本目录做人物网络与史料实体抽取两个基础练习。

**依赖**：`networkx` + 零依赖图表工具。PageRank 用纯 Python 迭代实现，不需要 scipy。

## 练习 10-A 历史人物关系网络

- **对应内容**：10.2 历史人物分析
- **数据**：`data/relations.csv`，30 位宋代词人、33 条关系边
- **注意**：人物取自宋代，但关系为教学设定，**非史料考据**

### 运行

```bash
python 10a_history_network.py
```

### 产出物

- `output/pagerank_top10.csv`：PageRank / 加权度数 / 度中心性
- `output/relation_network.svg`：网络图（红色为 PageRank 前五）

## 练习 10-B 历史文本 NER

- **对应内容**：10.1 史料 OCR/NLP
- **工具**：词典 + 上下文规则（零依赖）
- **数据**：`data/qing_shi_gao_sample.txt`（仿史书语体的教学文本，非《清史稿》原文）

### 运行

```bash
python 10b_ner.py
```

### 产出物

- `output/ner_result.csv`：实体位置、文本、类型
- `output/annotated.txt`：带标注的阅读版
- `output/evaluation.csv`：精确率 / 召回率 / F1

### 为什么要故意漏掉三个实体

规则词典未收"袁枚""南京""内阁学士"。人工标注有 28 种实体，规则识别 25 种，召回率 89.3%。这个缺口用于讨论词典方法的覆盖边界——换用 HanLP 等统计模型会怎样变化，见 `report.md`。

## 评分

见 `../common/rubric.md`。
