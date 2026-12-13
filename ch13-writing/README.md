# 第 13 章 数字人文与文艺创作 · 练习

对应教材 13.1 AI 创意写作、13.2 长篇小说创作、13.3 AI 视觉艺术（本目录聚焦前两节）。

**依赖**：零第三方依赖。工具不调用 LLM，而是处理已保存的初稿/定稿，把人机协作过程留痕。

## 练习 13-A AI 辅助诗歌创作

- **对应内容**：13.1 AI 创意写作；13.3 人机协作理念
- **流程**：发散意象 → 生成初稿 → 人工改 5 处 → 对比反思

### 运行

```bash
python 13a_poem_workflow.py
# 浏览器打开 output/poem_comparison.html
```

- `data/prompt_13a.md`：三步提示词与修改自检清单
- `data/poem_draft.md`：AI 初稿（12 行）
- `data/poem_final.md`：人工定稿 + 5 处修改记录
- `output/poem_comparison.csv` / `.html`：逐行对照

### 换成自己的创作

用任意 LLM 按 `prompt_13a.md` 生成初稿，保存到 `data/poem_draft.md`；手工修改后保存到 `poem_final.md`；在定稿末尾补修改记录表。脚本会重新统计改动行数。

## 练习 13-B AI 辅助小说世界观构建

- **对应内容**：13.2 长篇小说创作
- **数据**：`data/worldview_draft.md`（548 字设定）、`data/novel_chapter1.md`（1448 字第一章）

### 运行

```bash
python 13b_worldbuilding.py
```

### 产出物

- `output/worldview_coverage.csv`：四类要素的关键词命中与示例句
- `output/worldview_coverage.html`：对照展示页

> 命中次数只是形式检查。它证明"某个词出现在章节里"，不证明设定被有机地写进叙事。文学判断须由读者完成。

## 评分

见 `../common/rubric.md`。
