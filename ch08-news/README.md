# 第 8 章 数字人文与新闻 · 练习

对应教材第 11 章"数字人文与传播"、第 14 章第三节"数字出版的现实挑战"。
用"合法源采集 + 摘要分类"建立新闻数据管道的基本手感。

**依赖**：零第三方依赖。有 `requests`/`matplotlib` 时 8-A 可在线抓取并输出 PNG；没有时自动降级为本地样例 + SVG。

## 练习 8-A 新闻网络爬虫（合法源）

- **对应内容**：8.1 新闻爬取；数据采集伦理
- **工具**：Python 标准库（`urllib`/`xml.etree` 解析 RSS），可选 `requests` + `matplotlib`
- **难度**：基础（30 分钟）

### 目标

1. 从公开 RSS 源抓取标题，解析 RSS 2.0 与 Atom 两种格式
2. 按发布日期过滤最近 7 天，写入 CSV
3. 统计每日篇数并出图

### 运行

```bash
python 8a_news_crawler.py --offline   # 无网络时的标准演示路径
python 8a_news_crawler.py             # 在线抓取；失败自动回退样例
python 8a_news_crawler.py --days 3 --feeds "名=URL,名2=URL2"
```

### 产出物

- `output/news_titles.csv`：day / title / link / pub_date / source / category
- `output/daily_count.svg`（无 matplotlib）或 `daily_count.png`（有 matplotlib）
- `report.md` 中的分析小结

### 合规要求

只用官方公开 RSS；遵守 `robots.txt` 与源站条款；相邻请求间隔 1.5 秒；不绕过登录墙与付费墙；保留署名。详见 `data/README.md`。

## 练习 8-B 新闻摘要与自动分类

- **对应内容**：8.2 自动摘要
- **工具**：Python 标准库（关键词规则 + 提取式摘要）
- **难度**：基础（30 分钟）

### 目标

1. 读取 8-A 的 CSV，生成 50 字内摘要（有正文列时按句打分提取，无正文时压缩标题）
2. 用五类关键词加权规则分类：政治 / 经济 / 文化 / 体育 / 科技
3. 对照样例中人工标注的 `category`，输出混淆矩阵

### 运行

```bash
python 8b_news_summary.py
```

### 产出物

- `output/summary_table.csv`：原标题 / 摘要 / 人工类别 / 预测类别 / 是否命中
- `output/confusion_matrix.csv` + `output/confusion_matrix.svg`

> **注意**：样例标题与规则词表同源，准确率必然偏高，不能当作模型泛化能力。这是教学演示，不是评测结论。进阶版请换用 unseen 标题或含正文的数据重测。

## 评分

见 `../common/rubric.md`。
