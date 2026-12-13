# 第 14 章 数字人文的伦理问题 · 练习

对应教材 14.1 人机关系的伦理审视、14.2 数字领域的隐私失衡、14.3 数字出版的现实挑战。

**依赖**：零第三方依赖。所有数据为教学模拟，不含真实个人信息。

## 练习 14-A AI 生成文本检测

- **对应内容**：14.1 AI 伦理
- **工具**：Python 标准库（句长、双字多样性、套语密度）

### 运行

```bash
python 14a_ai_detector.py
```

### 产出物

- `output/detection_table.csv`：逐篇特征与判定
- `output/evaluation.csv`：TP / FP / TN / FN 与准确率
- `output/detection_report.md`：方法边界说明

### 方法边界

这是启发式规则，不是可靠检测器。评分公式与阈值（55）都可调；文本稍作改写就能绕过。用它讨论"检测工具的可靠性边界"，不要用它判定真实稿件的作者身份。

## 练习 14-B 数据隐私自查

- **对应内容**：14.2 隐私失衡
- **工具**：Python 标准库（权限清单复核 + 风险打分）

### 运行

```bash
python 14b_privacy_audit.py
# 浏览器打开 output/privacy_report.html
```

### 产出物

- `output/privacy_audit.csv`：逐项权限与处理建议
- `output/privacy_summary.csv`：按 App 汇总
- `output/privacy_report.html`：可视化审查表
- `output/suggestions.md`：处置顺序建议

### 风险分口径

未明示 +2、非必要 +2、共享第三方 +1、长期或未知留存 +1；≥4 判高风险。这是教学用自定规则，不是权威评估标准。真实自查须逐项核对系统设置与隐私政策。

## 评分

见 `../common/rubric.md`。
