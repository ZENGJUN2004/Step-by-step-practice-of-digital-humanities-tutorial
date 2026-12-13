#!/usr/bin/env python3
"""
Exercise 8-A: 新闻网络爬虫（合法 RSS 源）
对应教材 8.1 网络爬虫、8.2 数据采集伦理

用 requests + BeautifulSoup 抓取合法 RSS 源（人民网/新华网等公开 RSS），
做 7 天标题采集，输出 CSV + 每日篇数折线图。

⚠ 合规提示：
   - 本练习只用"官方公开 RSS 源"，遵守 robots.txt 与来源方使用条款
   - 不绕过登录墙 / 付费墙，不抓取非公开内容
   - 高频抓取前请确认源方允许，并保留署名

用法:
    pip install requests beautifulsoup4 matplotlib
    python 8a_news_crawler.py            # 抓取默认源
    python 8a_news_crawler.py --days 7   # 回看 7 天
    # 结果在 output/news_titles.csv + output/daily_count.png
"""
import argparse
import csv
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

import xml.etree.ElementTree as ET

try:
    import requests
except ImportError:  # 零依赖环境：在线抓取不可用，离线样例仍可运行
    requests = None

try:
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    matplotlib.rcParams["axes.unicode_minus"] = False
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz  # noqa: E402


# 默认合法 RSS 源（可在 data/README.md 查看来源与署名说明）
# 注意：国内媒体（人民网/新华网）的 RSS 端点近年多已下线，
# 这里默认改用稳定可达的公开 RSS 源作为示例；可替换为任意公开 RSS。
DEFAULT_FEEDS = {
    "bbc_world": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "bbc_top": "https://feeds.bbci.co.uk/news/rss.xml",
    "fox_latest": "https://feeds.foxnews.com/foxnews/latest",
}

# 礼貌性：相邻请求间隔（秒），避免对源方服务器造成压力
REQUEST_DELAY = 1.5


def fetch_feed(url: str) -> list[dict]:
    """
    抓取一个 RSS 源，解析出标题条目。
    返回 [{title, link, pub_date, source}]。
    支持 RSS 2.0（<item>）与 Atom（<entry>）两种常见格式。
    """
    items = []
    if requests is None:
        print("[fetch] 未安装 requests，跳过在线抓取（可用 --offline 运行样例）")
        return items
    headers = {
        "User-Agent": "Mozilla/5.0 (DH-Tutorial/8a) +educational-use",
        "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
    }
    try:
        r = requests.get(url, headers=headers, timeout=20)
        r.raise_for_status()
    except requests.RequestException as e:
        print(f"[fetch] 请求失败 {url} : {e}")
        return items

    # 有些源返回非 UTF-8，尝试多种编码
    text = None
    for enc in ("utf-8", "gbk", "gb18030", "utf-16"):
        try:
            text = r.content.decode(enc)
            break
        except (UnicodeDecodeError, LookupError):
            continue
    if text is None:
        text = r.text

    root = None
    for parser in (ET.fromstring,):
        try:
            root = ET.fromstring(text.encode("utf-8"))
            break
        except ET.ParseError:
            continue
    if root is None:
        print(f"[fetch] XML 解析失败 {url}")
        return items

    ns_item = (
        root.tag.split("}")[-1].lower().split("[")[0]
    )
    # RSS 2.0: channel/item ; Atom: feed/entry
    tag_lower = root.tag.split("}")[-1].lower()
    child_tag = "item" if tag_lower == "channel" else "entry"

    for node in root.iter():
        tag = node.tag.split("}")[-1].lower()
        if tag != child_tag:
            continue
        title = link = pub = ""
        for c in node:
            ct = c.tag.split("}")[-1].lower()
            if ct == "title" and c.text:
                title = c.text.strip()
            elif ct == "link" and c.text:
                link = c.text.strip()
            elif ct in ("pubdate", "published", "updated", "dc:date", "dcdate"):
                pub = (c.text or "").strip()
        if title:
            items.append({
                "title": title,
                "link": link,
                "pub_date": pub,
                "source": urlparse(url).netloc,
            })
    print(f"[fetch] {url} -> {len(items)} 条")
    return items


def parse_pub_date(s: str) -> datetime | None:
    """尽量解析多种日期格式，失败返回 None。"""
    if not s:
        return None
    from email.utils import parsedate_to_datetime
    s = s.strip()
    try:
        return parsedate_to_datetime(s)  # RFC 822（RSS pubDate）
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(
                s.replace("Z", "+0000"), fmt
            ).replace(tzinfo=None)
        except ValueError:
            continue
    return None


def filter_last_n_days(items: list[dict], days: int) -> list[dict]:
    """保留最近 N 天内的条目（无日期的也保留，标记 date='unknown'）。"""
    cutoff = datetime.now() - timedelta(days=days)
    out = []
    for it in items:
        dt = parse_pub_date(it["pub_date"])
        if dt is None:
            it["day"] = "unknown"
        elif dt < cutoff:
            continue
        else:
            it["day"] = dt.strftime("%Y-%m-%d")
        out.append(it)
    return out


def daily_counts(items: list[dict]) -> dict:
    """按天统计篇数。"""
    counts = {}
    for it in items:
        d = it.get("day", "unknown")
        counts[d] = counts.get(d, 0) + 1
    return dict(sorted(counts.items()))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--feeds", default=None,
                    help="JSON 或逗号分隔的 URL 列表，默认用 DEFAULT_FEEDS")
    ap.add_argument("--days", type=int, default=7,
                    help="回看最近 N 天（默认 7）")
    ap.add_argument("--output", default="output", type=Path)
    ap.add_argument("--offline", action="store_true",
                    help="不联网，直接用 data/sample_news.csv 演示完整流程")
    args = ap.parse_args()

    feeds = dict(DEFAULT_FEEDS)
    if args.feeds:
        # 支持 "name1=url1,name2=url2" 形式
        feeds = {}
        for part in args.feeds.split(","):
            if "=" in part:
                name, url = part.split("=", 1)
                feeds[name.strip()] = url.strip()
        print(f"[feeds] 使用自定义源：{list(feeds)}")

    sample_path = Path(__file__).parent / "data" / "sample_news.csv"

    def load_sample() -> list[dict]:
        with open(sample_path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        keep = sorted({r["day"] for r in rows})[-args.days:]
        return [r for r in rows if r["day"] in keep]

    all_items = []
    if args.offline:
        all_items = load_sample()
        print(f"[offline] 使用本地样例 {sample_path}，共 {len(all_items)} 条")
    else:
        for name, url in feeds.items():
            print(f"\n=== 抓取源 [{name}] ===")
            items = fetch_feed(url)
            items = filter_last_n_days(items, args.days)
            all_items.extend(items)
            time.sleep(REQUEST_DELAY)  # 礼貌间隔
        if not all_items:
            print("\n[warn] 在线源无数据，自动回退到本地样例以保证流程可复现。")
            all_items = load_sample()

    # 输出 CSV
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "news_titles.csv"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["day", "title", "link", "pub_date", "source", "category"])
        for it in sorted(all_items, key=lambda x: x.get("day", "")):
            w.writerow([
                it.get("day", ""),
                it.get("title", ""),
                it.get("link", ""),
                it.get("pub_date", ""),
                it.get("source", ""),
                it.get("category", ""),
            ])
    print(f"\n[csv] 共 {len(all_items)} 条 -> {csv_path}")

    # 每日篇数折线图
    counts = daily_counts(all_items)
    print("[daily] 每日篇数：")
    for d, c in counts.items():
        print(f"  {d}: {c}")

    days = [d for d in counts if d != "unknown"]
    vals = [counts[d] for d in days]
    title = f"最近 {args.days} 天每日新闻篇数"
    if plt is not None:
        fig, ax = plt.subplots(figsize=(9, 4.5))
        if days:
            ax.bar(days, vals, color="#3498db", alpha=0.85)
            for i, v in enumerate(vals):
                ax.text(i, v + 0.05, str(v), ha="center", fontsize=9)
        else:
            ax.text(0.5, 0.5, "无数据", ha="center", va="center", fontsize=14)
        ax.set_title(title, fontsize=13)
        ax.set_xlabel("日期")
        ax.set_ylabel("篇数")
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        out_png = out_dir / "daily_count.png"
        plt.savefig(out_png, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"[plot] 每日篇数图 -> {out_png}")
    else:
        out_svg = out_dir / "daily_count.svg"
        viz.svg_bar(out_svg, title, days or ["无数据"], vals or [0], "日期", "篇数")
        print(f"[plot] 无 matplotlib，改输出 SVG -> {out_svg}")


if __name__ == "__main__":
    main()
