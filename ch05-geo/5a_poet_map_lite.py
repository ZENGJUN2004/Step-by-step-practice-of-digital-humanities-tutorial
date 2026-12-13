#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 5-A：唐代诗人出生地地图（离线版）。

原版 5a_poet_map.py 依赖 requests 联网查 Nominatim，并用 Leaflet CDN 画地图。
本版内置样例坐标，导出 GeoJSON 与纯 SVG 地图，零依赖、离线可复现。

用法：python 5a_poet_map_lite.py
"""
from __future__ import annotations

import csv
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz

# 样例坐标（与 data/trajectories.json 同一量级；教学用近似值，非考据成果）
COORDS = {
    "吉尔吉斯斯坦托克马克附近": (73.10, 44.51),
    "河南省巩义市": (113.01, 34.82),
    "河南省新郑市": (113.72, 34.40),
    "山西省永济市": (110.87, 34.90),
    "河南省郑州市荥阳区": (113.51, 34.80),
}
COLORS = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad", "#d35400"]


def load_poets(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def export_geojson(poets: list[dict], out: Path) -> None:
    features = []
    for p in poets:
        city = p["modern_city"].strip()
        lon, lat = COORDS.get(city, (None, None))
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lon, lat]} if lon else None,
            "properties": {
                "poet": p["poet"], "era": p["era"],
                "birth_year": p["birth_year"], "death_year": p["death_year"],
                "birthplace": p["birthplace"], "modern_city": city,
                "coordinate_source": "内置样例坐标（教学用近似值）" if lon else "未定位",
            },
        })
    viz.write_text(out, json.dumps({"type": "FeatureCollection",
                                    "name": "tang_poet_birthplaces_offline",
                                    "features": features}, ensure_ascii=False, indent=2))


def svg_map(poets: list[dict], out: Path) -> None:
    w, h = 900, 620
    x0, x1, y0, y1 = 70.0, w - 40.0, 60.0, h - 70.0
    lon_min, lon_max, lat_min, lat_max = 70.0, 116.0, 28.0, 47.0

    def px(lon: float) -> float:
        return x0 + (lon - lon_min) / (lon_max - lon_min) * (x1 - x0)

    def py(lat: float) -> float:
        return y1 - (lat - lat_min) / (lat_max - lat_min) * (y1 - y0)

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
             f'viewBox="0 0 {w} {h}" font-family="Microsoft YaHei, SimHei, sans-serif">',
             '<rect width="100%" height="100%" fill="#f8fbff"/>',
             f'<text x="{w/2:.0f}" y="32" text-anchor="middle" font-size="17" '
             f'font-weight="bold" fill="#2c3e50">唐代诗人出生地（离线样例坐标）</text>']
    # 经纬网
    for lon in range(70, 117, 10):
        parts.append(f'<line x1="{px(lon):.1f}" y1="{y0}" x2="{px(lon):.1f}" y2="{y1}" '
                     f'stroke="#dfe8f0" stroke-dasharray="4 4"/>')
        parts.append(f'<text x="{px(lon):.1f}" y="{y1+18}" text-anchor="middle" '
                     f'font-size="10" fill="#7f8c8d">{lon}°E</text>')
    for lat in range(30, 48, 5):
        parts.append(f'<line x1="{x0}" y1="{py(lat):.1f}" x2="{x1}" y2="{py(lat):.1f}" '
                     f'stroke="#dfe8f0" stroke-dasharray="4 4"/>')
        parts.append(f'<text x="{x0-8}" y="{py(lat)+4:.1f}" text-anchor="end" '
                     f'font-size="10" fill="#7f8c8d">{lat}°N</text>')

    for i, p in enumerate(poets):
        city = p["modern_city"].strip()
        coord = COORDS.get(city)
        if not coord:
            continue
        lon, lat = coord
        cx, cy = px(lon), py(lat)
        color = COLORS[i % len(COLORS)]
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="{color}" '
                     f'stroke="#fff" stroke-width="2"/>')
        parts.append(f'<text x="{cx+12:.1f}" y="{cy-6:.1f}" font-size="12" '
                     f'fill="#2c3e50">{html.escape(p["poet"])}</text>')
        parts.append(f'<text x="{cx+12:.1f}" y="{cy+9:.1f}" font-size="9" '
                     f'fill="#7f8c8d">{html.escape(p["modern_city"])}</text>')

    parts.append(f'<text x="{w/2:.0f}" y="{h-18}" text-anchor="middle" font-size="11" '
                 f'fill="#95a5a6">坐标来自内置样例表；导入 QGIS 可用同目录 GeoJSON 叠加真实底图</text>')
    parts.append("</svg>")
    viz.write_text(out, "\n".join(parts))


def main() -> None:
    poets = load_poets(Path("data/poets.csv"))
    out = Path("output")
    viz.ensure_dir(out)
    export_geojson(poets, out / "poet_birthplaces.geojson")
    svg_map(poets, out / "poet_map.svg")
    viz.write_csv(out / "poet_coordinates.csv",
                  ["poet", "birthplace", "modern_city", "lon", "lat", "source"],
                  [[p["poet"], p["birthplace"], p["modern_city"],
                    COORDS.get(p["modern_city"], (None, None))[0],
                    COORDS.get(p["modern_city"], (None, None))[1],
                    "内置样例坐标" if p["modern_city"] in COORDS else "未定位"] for p in poets])
    print(f"[load] {len(poets)} 位诗人，{len(COORDS)} 个内置坐标")
    print("[out] output/poet_birthplaces.geojson / poet_map.svg / poet_coordinates.csv")


if __name__ == "__main__":
    main()
