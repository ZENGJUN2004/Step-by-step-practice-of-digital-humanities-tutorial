#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 11-B：信息茧房可视化（零依赖）。

对应教材 11.2 信息茧房。用模拟的兴趣分布数据画多系列折线，
并计算香农熵与首位占比， quantifying 兴趣集中趋势。

用法：python 11b_filter_bubble.py
产出：output/interest_drift.svg、output/diversity.svg、
      output/bubble_index.csv
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402

CATS = ["文学", "科技", "体育", "娱乐", "政治"]


def main() -> None:
    rows = viz.read_csv("data/interest_drift.csv")
    weeks = [int(r["week"]) for r in rows]
    series = {c: (weeks, [float(r[c]) for r in rows]) for c in CATS}
    viz.svg_line("output/interest_drift.svg", "兴趣分布随时间的漂移（模拟数据）",
                 series, "周", "兴趣份额（%）")

    index_rows = []
    for r in rows:
        vals = [float(r[c]) for c in CATS]
        total = sum(vals)
        props = [v / total for v in vals if v > 0]
        entropy = -sum(p * math.log2(p) for p in props)
        index_rows.append([r["week"], round(entropy, 4), round(max(props), 4)])
    viz.write_csv("output/bubble_index.csv", ["week", "entropy", "top_share"], index_rows)
    viz.svg_line("output/diversity.svg", "兴趣多样性：香农熵与首位占比",
                 {"香农熵": (weeks, [r[1] for r in index_rows]),
                  "首位占比": (weeks, [r[2] for r in index_rows])},
                 "周", "数值")

    first, last = index_rows[0], index_rows[-1]
    print(f"[data] {len(rows)} 周 / {len(CATS)} 类兴趣")
    print(f"[index] 第{first[0]}周 熵={first[1]:.4f} 首位占比={first[2]:.1%}")
    print(f"[index] 第{last[0]}周 熵={last[1]:.4f} 首位占比={last[2]:.1%}")
    print("[out] output/interest_drift.svg / diversity.svg / bubble_index.csv")


if __name__ == "__main__":
    main()
