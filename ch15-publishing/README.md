# 第 15 章 数字人文与出版 · 练习

对应教材 14.3 数字出版的现实挑战、15.1 数字人文技术对传统人文研究的影响、15.2 数字人文研究新范式的基本特征。

**依赖**：零第三方依赖。本目录不编译 PDF——需要 Overleaf 或本地 TeX 发行版。

## 练习 15-A LaTeX 排版学术短文

- **对应内容**：15.1 数字出版
- **源文件**：`data/essay.tex`（ctexart 文档类，含第 13 章诗作与参考文献）

### 运行

```bash
python 15a_latex_check.py
# 浏览器打开 output/essay_preview.html 查看正文预览
```

### 产出物

- `output/latex_checklist.md`：结构检查（文档类、中文支持、环境配对、引用完整性）
- `output/essay_preview.html`：正文的 HTML 预览

### 编译 PDF

把 `data/essay.tex` 与 `data/references.bib` 上传到 Overleaf，选择 XeLaTeX 编译。
本仓库只做结构检查，不提供 PDF——当前环境未安装 TeX 发行版。

## 练习 15-B 文献管理与引用核对

- **对应内容**：15.2 开放获取
- **数据**：`data/references.bib`，8 条示例文献

### 运行

```bash
python 15b_bibtex_manager.py
# 浏览器打开 output/bibliography.html
```

### 产出物

- `output/bibliography.html`：文献清单
- `output/bib_stats.csv`：类型与年份统计
- `output/citation_check.csv`：正文引用键与文献库的双向核对

### 数据边界

示例条目只列核心元数据，开放获取状态未逐条核实。正式引用前须用 Zotero 检索完整信息并确认授权；详见 `data/README.md`。

## 评分

见 `../common/rubric.md`。
