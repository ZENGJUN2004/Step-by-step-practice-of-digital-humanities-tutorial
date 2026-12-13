#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 14-B：App 数据收集权限审查（零依赖）。

读取模拟的权限清单，逐项复核明示、必要性与共享情况，汇总风险并生成建议。
数据为教学示例，不代表任何真实 App 的实际行为。

用法：python 14b_privacy_audit.py
产出：output/privacy_audit.csv、output/privacy_summary.csv、
      output/privacy_report.html、output/suggestions.md
"""
from __future__ import annotations

import html
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402


def advice(r: dict, level: str) -> str:
    if r["necessary"] == "否" and r["declared"] == "否":
        return "关闭该权限；若功能受影响，改用不需要此权限的替代应用"
    if r["necessary"] == "否":
        return "在设置中改为「仅使用时允许」，或关闭后观察功能是否仍可用"
    if r["third_party"] == "是":
        return "保留必要性，但在隐私设置中关闭向第三方共享"
    if r["retention"] in ("长期", "未知"):
        return "确认留存期限；删除历史数据，退出登录前清除本地缓存"
    return "属于完成核心功能所需，保持现有设置即可"


def main() -> None:
    rows = viz.read_csv("data/app_permissions.csv")
    table = []
    for r in rows:
        score = 0
        score += 2 if r["declared"] == "否" else 0
        score += 2 if r["necessary"] == "否" else 0
        score += 1 if r["third_party"] == "是" else 0
        score += 1 if r["retention"] in ("长期", "未知") else 0
        level = "高" if score >= 4 else ("中" if score >= 2 else "低")
        table.append([r["app"], r["permission"], r["purpose"], r["declared"],
                      r["necessary"], r["retention"], r["third_party"],
                      score, level, advice(r, level)])
    viz.write_csv("output/privacy_audit.csv",
                  ["应用", "权限", "声称用途", "是否明示", "是否必要", "留存期限",
                   "共享第三方", "风险分", "复核等级", "处理建议"], table)

    stats: dict[str, dict[str, int]] = defaultdict(
        lambda: {"total": 0, "high": 0, "undeclared": 0, "unnecessary": 0})
    for row in table:
        s = stats[row[0]]
        s["total"] += 1
        s["high"] += int(row[8] == "高")
        s["undeclared"] += int(row[3] == "否")
        s["unnecessary"] += int(row[4] == "否")
    viz.write_csv("output/privacy_summary.csv",
                  ["应用", "权限项数", "高风险项", "未明示项", "非必要项"],
                  [[app, s["total"], s["high"], s["undeclared"], s["unnecessary"]]
                   for app, s in stats.items()])

    trs = "\n".join(
        "<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in row) + "</tr>"
        for row in table)
    viz.write_text("output/privacy_report.html", f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>App 权限自查 · 第 14 章</title>
<style>
body {{ font-family:"Microsoft YaHei",sans-serif; padding:24px; background:#f7f7f5; }}
h1 {{ font-size:22px; }} table {{ border-collapse:collapse; width:100%; background:#fff; font-size:13px; }}
th,td {{ border:1px solid #ddd; padding:7px 9px; text-align:left; }}
th {{ background:#e8e8e2; }}
</style></head><body>
<h1>三个常用 App 的数据权限自查（模拟数据）</h1>
<table><tr><th>应用</th><th>权限</th><th>用途</th><th>明示</th><th>必要</th>
<th>留存</th><th>第三方</th><th>风险分</th><th>等级</th><th>建议</th></tr>
{trs}</table></body></html>
""")

    lines = ["# 数据隐私自查建议", "", "本次审查只依据模拟的权限清单。真实自查须逐项到系统设置中核对，",
             "并阅读各应用的隐私政策；不要仅凭应用内说明判断。", "",
             "## 逐 App 结论", ""]
    for app, s in stats.items():
        lines.append(f"- **{app}**：共 {s['total']} 项权限，其中高风险 {s['high']} 项、"
                     f"未明示 {s['undeclared']} 项、"
                     f"非必要 {s['unnecessary']} 项。")
    lines += ["", "## 通用处置顺序", "",
              "1. 先关「非必要且未明示」的权限，这类权限没有可核验的用途。",
              "2. 再处理「非必要但已明示」的权限，改为使用时询问。",
              "3. 对必要权限检查共享范围与留存期限，关闭第三方共享。",
              "4. 每季度复查一次；应用更新后权限可能重新开启。", ""]
    viz.write_text("output/suggestions.md", "\n".join(lines))
    print(f"[audit] {len(rows)} 项权限 / {len(stats)} 个 App")
    for app, s in stats.items():
        print(f"  {app}: 高风险 {s['high']} / 未明示 {s['undeclared']} / 非必要 {s['unnecessary']}")
    print("[out] output/privacy_audit.csv / privacy_summary.csv / privacy_report.html / suggestions.md")


if __name__ == "__main__":
    main()
