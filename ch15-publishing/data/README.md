# 第 15 章数据说明

## `essay.tex`

- 由本仓库编写的 LaTeX 教学示例，排版第 13 章的诗作与修改说明。
- 使用 `ctexart` 文档类支持中文；参考文献用 BibTeX（`references.bib`）。
- 未编译 PDF：当前环境没有 TeX 发行版。用 Overleaf 上传 `essay.tex` 与 `references.bib` 即可编译。

## `references.bib`

- **8 条示例文献**（6 种书、2 篇论文），只列作者、题名、出版者/期刊、年份。
- **开放获取状态未核实**。这些条目用于演示 BibTeX 解析与引用核对，不作为可直接提交的参考文献。
- 正式练习要求：用 Zotero 围绕一个选题收集 10 篇已确认 OA 的文献，导出 BibTeX，替换本文件，再重跑 `15b_bibtex_manager.py`。

## 换成自己的文献库

1. 在 Zotero 中建立分组，导入 10 篇 OA 文献；
2. 导出为 BibTeX，覆盖 `data/references.bib`；
3. 在 `essay.tex` 中用 `\cite{引用键}` 插入至少 3 处引用；
4. 重跑两个脚本，确认 `citation_check.csv` 中没有"在 bib=否"的键。

## OA 核验清单

- 是否有公开全文链接（DOAJ、出版社 OA 页面或机构库）？
- 许可类型是否明确（CC BY / CC BY-NC / 公共领域）？
- 引用时是否需要注明版本与访问日期？
- 数据库条目是否已核对作者、年份、卷期、页码？
