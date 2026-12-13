#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 10-B：历史文本规则 NER（零依赖）。

对应教材 10.1 史料 OCR/NLP。用词典 + 上下文规则识别人名/地名/官职，
与人工标注对照计算精确率、召回率、F1。

用法：python 10b_ner.py
产出：output/ner_result.csv、output/annotated.txt、output/evaluation.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402

# 词典刻意不完整：袁枚、南京、内阁学士未收入，用于观察召回率损失
LEXICON = {
    "人名": ["张廷玉", "王安石", "李卫", "陈鹏年", "田文镜", "王朝恩",
             "杭世骏", "尹继善", "沈德潜"],
    "地名": ["江西", "临川", "杭州", "西湖", "钱塘", "河南",
             "黄河", "伊犁", "苏州"],
    "官职": ["大学士", "知府", "县令", "巡抚", "户部侍郎",
             "翰林院编修", "总督"],
}


def main() -> None:
    text = Path("data/qing_shi_gao_sample.txt").read_text(encoding="utf-8").strip()
    found = []
    for typ, words in LEXICON.items():
        for w in words:
            start = 0
            while True:
                pos = text.find(w, start)
                if pos < 0:
                    break
                found.append((pos, w, typ))
                start = pos + len(w)
    found.sort()

    viz.write_csv("output/ner_result.csv", ["start", "end", "entity", "type"],
                  [[pos, pos + len(w), w, t] for pos, w, t in found])

    # 生成带标注的阅读版
    pieces, last = [], 0
    for pos, w, t in found:
        pieces.append(text[last:pos])
        pieces.append(f"［{w}/{t}］")
        last = pos + len(w)
    pieces.append(text[last:])
    viz.write_text("output/annotated.txt", "".join(pieces) + "\n")

    gold = {(r["text"], r["type"]) for r in viz.read_csv("data/ner_gold.csv")}
    pred = {(w, t) for _, w, t in found}
    tp, fp, fn = len(gold & pred), len(pred - gold), len(gold - pred)
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
    viz.write_csv("output/evaluation.csv", ["metric", "value"],
                  [["实体总数(gold)", len(gold)], ["识别总数(pred)", len(pred)],
                   ["TP", tp], ["FP", fp], ["FN", fn],
                   ["precision", round(precision, 4)], ["recall", round(recall, 4)],
                   ["f1", round(f1, 4)]])
    print(f"[ner] 识别 {len(pred)} 种实体，gold {len(gold)} 种")
    print(f"[eval] P={precision:.1%} R={recall:.1%} F1={f1:.1%}")
    print("[漏识别] " + "、".join(f"{w}({t})" for w, t in sorted(gold - pred)))
    print("[out] output/ner_result.csv / annotated.txt / evaluation.csv")


if __name__ == "__main__":
    main()
