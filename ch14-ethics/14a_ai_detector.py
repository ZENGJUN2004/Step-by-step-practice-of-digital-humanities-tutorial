#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 14-A：AI 生成文本检测（启发式规则，零依赖）。

用句长、用字多样性与套语密度计算"AI 嫌疑分"。这是教学演示，
不是可靠的检测器：规则可被轻易绕过，样本量也不足以评测。

用法：python 14a_ai_detector.py
产出：output/detection_table.csv、output/evaluation.csv、
      output/detection_report.md
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402

CLICHES = ["首先", "其次", "总之", "综上所述", "值得注意的是", "一方面", "另一方面",
           "由此可见", "非常", "显著", "广泛", "应当", "需要", "重要", "核心",
           "层面", "领域", "最终", "实现", "推动", "加强", "当前阶段"]


def features(text: str) -> dict:
    sents = [s for s in re.split(r"[。！？!?]", text) if s.strip()]
    lens = [len(re.findall(r"[\u4e00-\u9fa5]", s)) for s in sents]
    avg = sum(lens) / len(lens) if lens else 0
    std = math.sqrt(sum((x - avg) ** 2 for x in lens) / len(lens)) if lens else 0
    chars = re.findall(r"[\u4e00-\u9fa5]", text)
    bigrams = [tuple(chars[i:i + 2]) for i in range(len(chars) - 1)]
    distinct = len(set(bigrams)) / len(bigrams) if bigrams else 1
    cliche = sum(text.count(w) for w in CLICHES)
    density = cliche / len(sents) if sents else 0
    score = min(100, round(density * 18 + avg * 0.8 + (1 - distinct) * 45))
    return {"avg_len": round(avg, 2), "std": round(std, 2),
            "distinct": round(distinct, 4), "cliche": cliche,
            "score": score, "sentences": len(sents)}


def main() -> None:
    rows = viz.read_csv("data/sample_texts.csv")
    table, tp = [], {"AI": 0, "人工": 0}
    confusion = {"TP": 0, "FP": 0, "TN": 0, "FN": 0}
    for r in rows:
        f = features(r["text"])
        verdict = "AI" if f["score"] >= 55 else "人工"
        table.append([r["id"], r["label"], f["sentences"], f["avg_len"], f["std"],
                      f["distinct"], f["cliche"], f["score"], verdict,
                      "是" if verdict == r["label"] else "否"])
        if verdict == "AI" and r["label"] == "AI":
            confusion["TP"] += 1
        elif verdict == "AI" and r["label"] == "人工":
            confusion["FP"] += 1
        elif verdict == "人工" and r["label"] == "人工":
            confusion["TN"] += 1
        else:
            confusion["FN"] += 1
    viz.write_csv("output/detection_table.csv",
                  ["id", "真实标签", "句数", "平均句长", "句长标准差", "双字多样性",
                   "套语次数", "嫌疑分", "判定", "是否正确"], table)
    acc = (confusion["TP"] + confusion["TN"]) / len(rows)
    viz.write_csv("output/evaluation.csv", ["metric", "value"],
                  [["样本数", len(rows)], ["TP", confusion["TP"]], ["FP", confusion["FP"]],
                   ["TN", confusion["TN"]], ["FN", confusion["FN"]],
                   ["准确率", round(acc, 4)], ["阈值", 55]])

    lines = ["# AI 文本检测练习说明", "",
             f"- 样本：{len(rows)} 篇（AI 3 / 人工 2）",
             f"- 判定阈值：嫌疑分 ≥ 55 判为 AI",
             f"- 结果：TP={confusion['TP']} FP={confusion['FP']} "
             f"TN={confusion['TN']} FN={confusion['FN']}，准确率 {acc:.0%}", "",
             "## 方法边界", "",
             "1. 特征来自句长、双字多样性与预设套语表。换一个写作风格，规律就失效。",
             "2. 套语表是人工列的，AI 可以避免使用这些词；人工作者也可能大量使用。",
             "3. 样本只有 5 篇，准确率不具统计意义，不能用于评价任何真实检测工具。",
             "4. 对开源检测器（如 DetectGPT）的评价应另做：记录模型版本、阈值、误报漏报样本。",
             ""]
    viz.write_text("output/detection_report.md", "\n".join(lines))
    print(f"[detect] {len(rows)} 篇，准确率 {acc:.0%}（{confusion}）")
    for r in table:
        print(f"  {r[0]} {r[1]}: 嫌疑分 {r[7]} -> {r[8]}")
    print("[out] output/detection_table.csv / evaluation.csv / detection_report.md")


if __name__ == "__main__":
    main()
