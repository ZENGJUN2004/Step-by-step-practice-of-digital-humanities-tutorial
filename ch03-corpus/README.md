# 第 3 章 语料库与语言 · 练习

本章对应教材 3.1 语料库建设、3.2 搭配统计、3.3 句法结构可视化。
用"搭配词统计 + 依存树"作为入门动手项目，建立语料库方法的基本手感。

## 练习 3-A  语料库搭配词统计（Collocation）

- **对应内容**：3.1 语料库建设、3.2 搭配统计
- **工具**：默认离线版 `3a_collocation_lite.py`（零依赖）；原版 `3a_collocation.py` 用 jieba + matplotlib
- **难度**：基础（30 分钟）

### 目标

对一个中英双语小语料（默认 `data/sample_corpus.txt`，约 500 字）做：
1. jieba 分词
2. 在指定关键词左右 ±N 词窗口内统计搭配词
3. 计算互信息（MI）作为搭配强度
4. 输出 CSV + 柱状图

### 产出物

- `output/collocations_<keyword>.csv`（搭配词表）
- `output/collocations_<keyword>_count.svg` / `_mi.svg`（共现次数与互信息柱状图）
- 一段分析小结（写在 `report.md`）

### 运行

```bash
# 离线版（零依赖，推荐）
python 3a_collocation_lite.py --keyword 雨 --window 5
python 3a_collocation_lite.py --keyword 母亲 --corpus data/sample_corpus.txt

# 原版（需 pip install jieba matplotlib）
python 3a_collocation.py --keyword 雨 --window 5
```

离线版用内置轻量词典做正向最大匹配，分词粒度不及 jieba；改换语料时建议用原版。

可以换不同关键词跑多次，比较搭配词的差异。

### 可选进阶

若想用 AntConc（GUI 工具）做同样的事：
1. 把 `data/sample_corpus.txt` 导入 AntConc
2. Tools → Collocation → 选关键词、设窗口 5、按 MI 排序
3. 导出 CSV，与 Python 结果对比

## 练习 3-B  spaCy 依存句法树

- **对应内容**：3.3 句法结构可视化
- **工具**：默认离线版 `3b_dependency_tree_lite.py`（规则近似，零依赖）；原版 `3b_dependency_tree.py` 用 spaCy + zh_core_web_sm
- **难度**：基础（30 分钟）

### 目标

对文学名句做依存句法标注，生成依存树 HTML，在浏览器中查看。

### 产出物

- `output/dep_tree.html`（内嵌 SVG 的依存树页面）
- `output/dependency_edges.csv`（依存边表）
- 一段分析小结（写在 `report.md`）

### 运行

```bash
# 离线版（零依赖，推荐）
python 3b_dependency_tree_lite.py
# 浏览器打开 output/dep_tree.html

# 原版（需 pip install spacy 并下载中文模型）
python -m spacy download zh_core_web_sm
python 3b_dependency_tree.py
```

离线版是规则近似标注，不是统计模型的句法分析；正式研究请用原版并人工校订。

### 数据说明

- `data/sample_sentence.txt` 含 4 条文学名句（朱自清、老舍、沈从文、曹禺）
- 可替换为任意句子，保持每行一句即可

## 评分

见 `../common/rubric.md`。
