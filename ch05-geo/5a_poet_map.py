#!/usr/bin/env python3
"""
Exercise 5-A: 唐代诗人出生地地图（QGIS 导入）
对应教材 5.1 地理人文、5.2 空间分析

用 Nominatim（OpenStreetMap）查询唐代诗人出生地，导出 GeoJSON，
提供 QGIS 导入指南（叠加唐代底图）。

用法:
    pip install requests
    python 5a_poet_map.py
    # 结果在 output/poet_map.geojson
    # 在 QGIS 中导入（见 README.md）
"""
import argparse
import csv
import json
import time
from pathlib import Path

import requests


NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
HEADERS = {"User-Agent": "digital-humanities-edu/1.0 (course project)"}


def geocode(query: str) -> dict:
    """
    查询 Nominatim，返回 {lat, lon, display_name, type}。
    若失败返回 {lat: None, lon: None}。
    """
    params = {
        "q": query,
        "format": "jsonv2",
        "limit": 1,
        "addressdetails": 0,
        "accept-language": "zh-CN,en",
    }
    try:
        resp = requests.get(NOMINATIM_URL, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if data:
            item = data[0]
            return {
                "lat": float(item["lat"]),
                "lon": float(item["lon"]),
                "display_name": item.get("display_name", ""),
                "type": item.get("type", "unknown"),
            }
    except Exception as e:
        print(f"[warn] geocode '{query}' failed: {e}")
    return {"lat": None, "lon": None, "display_name": "", "type": "error"}


def load_poets(path: Path) -> list[dict]:
    """从 CSV 读取诗人信息。"""
    poets = []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            poets.append(row)
    return poets


def make_geojson(poets: list[dict], out_path: Path) -> None:
    """导出 GeoJSON FeatureCollection。"""
    features = []
    for p in poets:
        modern = p.get("modern_city", "").strip()
        birth = p.get("birthplace", "").strip()
        # 优先用现代城市名查 Nominatim（更准确），fallback 用古地名
        query = modern if modern else birth
        if not query:
            print(f"[skip] {p['poet']}: 无出生地")
            continue

        print(f"[query] {p['poet']} → {query}")
        geo = geocode(query)
        time.sleep(1.2)  # Nominatim 限速 1 req/s

        properties = {
            "poet": p["poet"],
            "era": p.get("era", "唐"),
            "birth_year": p.get("birth_year", ""),
            "death_year": p.get("death_year", ""),
            "birthplace": birth,
            "modern_city": modern,
            "nominatim_query": query,
            "nominatim_name": geo.get("display_name", ""),
            "nominatim_type": geo.get("type", ""),
        }

        if geo["lat"] is not None:
            feat = {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [geo["lon"], geo["lat"]],
                },
                "properties": properties,
            }
        else:
            feat = {
                "type": "Feature",
                "geometry": None,
                "properties": properties,
            }
        features.append(feat)

    geojson = {
        "type": "FeatureCollection",
        "name": "tang_poet_birthplaces",
        "features": features,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(geojson, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[geojson] saved -> {out_path}")
    print(f"  共 {len(features)} 个诗人，其中 {sum(1 for f in features if f['geometry'])} 个成功定位")


def make_map_html(geojson_path: Path, out_path: Path) -> None:
    """生成一个简易 HTML 地图（Leaflet），可离线查看。"""
    gj = json.loads(geojson_path.read_text(encoding="utf-8"))
    # 提取坐标
    points = []
    for f in gj["features"]:
        if f["geometry"]:
            pts = f["geometry"]["coordinates"]
            props = f["properties"]
            points.append({
                "lat": pts[1],
                "lon": pts[0],
                "poet": props["poet"],
                "modern": props["modern_city"],
                "birth": props["birthplace"],
            })

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>唐代诗人出生地 · 练习 5-A</title>
<style>
  body {{ font-family: "Microsoft YaHei", sans-serif; margin: 0; }}
  #map {{ height: 100vh; }}
  h1 {{ position: absolute; top: 10px; left: 10px; z-index: 1000;
       background: rgba(255,255,255,0.9); padding: 8px 16px; border-radius: 6px;
       font-size: 16px; }}
</style>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
</head>
<body>
<h1>唐代诗人出生地</h1>
<div id="map"></div>
<script>
var map = L.map('map').setView([35, 105], 4);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {{
  attribution: '© OpenStreetMap contributors'
}}).addTo(map);

var points = {json.dumps(points, ensure_ascii=False)};
points.forEach(function(p) {{
  if (p.lat == null || p.lon == null) return;
  var marker = L.circleMarker([p.lat, p.lon], {{
    radius: 8, color: '#e74c3c', fillColor: '#e74c3c', fillOpacity: 0.8
  }}).addTo(map);
  marker.bindPopup(
    '<b>' + p.poet + '</b><br>' +
    '古地名: ' + p.birth + '<br>' +
    '现代: ' + p.modern + '<br>' +
    '<small>(' + p.lat.toFixed(4) + ', ' + p.lon.toFixed(4) + ')</small>'
  );
}});
</script>
</body>
</html>"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(f"[html] saved -> {out_path}")
    print("[tip] 浏览器打开 output/poet_map.html 查看地图")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="data/poets.csv")
    ap.add_argument("--output", default="output", type=Path)
    ap.add_argument("--no-geocode", action="store_true",
                    help="跳过 Nominatim 查询（离线模式），仅导出占位 GeoJSON")
    args = ap.parse_args()

    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise SystemExit(f"csv not found: {csv_path}")

    poets = load_poets(csv_path)
    print(f"[load] {csv_path.name}: {len(poets)} poets")

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    geojson_path = out_dir / "poet_map.geojson"

    if args.no_geocode:
        # 离线模式：用占位坐标
        print("[offline] 使用占位坐标（不调 Nominatim）")
        placeholder_latlons = {
            "李白": (44.5, 73.0),    # 碎叶城
            "杜甫": (34.8, 113.0),    # 巩县
            "白居易": (34.4, 113.7),  # 新郑
            "王维": (34.9, 110.8),    # 蒲州
            "李商隐": (34.8, 113.5),  # 荥阳
        }
        features = []
        for p in poets:
            latlon = placeholder_latlons.get(p["poet"], (35.0, 110.0))
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [latlon[1], latlon[0]]},
                "properties": {k: p.get(k, "") for k in
                                ["poet", "era", "birth_year", "death_year", "birthplace", "modern_city"]},
            })
        geojson = {"type": "FeatureCollection", "name": "tang_poet_birthplaces", "features": features}
        geojson_path.write_text(json.dumps(geojson, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[geojson] saved -> {geojson_path}")
    else:
        make_geojson(poets, geojson_path)

    # 生成 HTML 地图
    make_map_html(geojson_path, out_dir / "poet_map.html")


if __name__ == "__main__":
    main()
