# 第 5 章 地理人文 · 练习

本章对应教材 5.1 地理人文、5.2 空间分析。
用"唐代诗人地图 + Leaflet 轨迹图"作为入门动手项目，建立空间分析方法的基本手感。

## 练习 5-A  唐代诗人出生地地图（QGIS 导入）

- **对应内容**：5.1 地理人文、5.2 空间分析
- **工具**：默认离线版 `5a_poet_map_lite.py`（零依赖）；原版 `5a_poet_map.py` 用 requests + Nominatim
- **难度**：基础（30 分钟）

### 目标

1. 读取 5 位唐代诗人的出生地数据
2. 用内置样例坐标导出 GeoJSON
3. 生成纯 SVG 地图；可选在 QGIS 中加载 GeoJSON 叠加底图

### 产出物

- `output/poet_birthplaces.geojson`（GeoJSON 点数据）
- `output/poet_map.svg`（离线矢量地图）
- `output/poet_coordinates.csv`（坐标表）
- 一段分析小结（写在 `report.md`）

### 运行

```bash
# 离线版（推荐，零依赖）
python 5a_poet_map_lite.py

# 原版（需 pip install requests，联网查 Nominatim）
python 5a_poet_map.py
# 无网络时：python 5a_poet_map.py --no-geocode
```

> 内置坐标是教学用近似值，不是考据成果。正式研究请用原版联网查询并核对地名。

### QGIS 导入步骤（详细）

1. **安装 QGIS**（3.0+ 均可）：https://qgis.org/downloads/
2. **加载 GeoJSON**：
   - 菜单栏 → 图层 → 添加图层 → 添加矢量图层
   - 数据源类型选 "文件"，浏览到 `output/poet_map.geojson`
   - 点击 "添加"
3. **叠加唐代底图**：
   - 方法 A：图层 → 添加图层 → 添加栅格图层 → 选 WMS
     - 添加 QGIS 自带底图服务（如 CartoDB Positron）
     - 或用历史地图：https://www.historicalatlas.com/ 下载唐代边界图
   - 方法 B：用插件 "QuickOSM" 搜索唐代边界
   - 方法 C：直接在 QGIS 中加载一张唐代地图栅格作为底图
4. **样式设置**：
   - 右键 GeoJSON 图层 → 属性 → 符号化
   - 点符号设为圆圈，按 `poet` 字段分色
   - 标签设为 `poet` 字段
5. **保存工程**：文件 → 保存

### 数据说明

- `data/poets.csv`：5 位唐代诗人（李白、杜甫、白居易、王维、李商隐）
- 包含古地名（birthplace）和现代对应城市（modern_city）
- Nominatim 查询优先用 modern_city（更准确）

## 练习 5-B  Leaflet.js 轨迹地图

- **对应内容**：5.2 空间分析、5.3 地理叙事
- **工具**：默认离线版 `5b_offline_map.py`（内联 SVG + 原生 JS，零依赖）；原版 `5b_leaflet_map.html` 用 Leaflet CDN
- **难度**：基础（30 分钟）

### 目标

画一个交互式轨迹地图，展示 10 个城市-事件节点和 6 条游历路线。

### 产出物

- `output/trajectory_map.html`（离线交互地图，点击节点看事件，可按诗人筛选）
- `output/trajectory_points.csv`（节点表）
- 一段分析小结（写在 `report.md`）

### 运行

```bash
# 离线版（推荐，零依赖）
python 5b_offline_map.py
# 浏览器打开 output/trajectory_map.html

# 原版：直接用浏览器打开 5b_leaflet_map.html（需联网加载 CDN 与瓦片）
```

### 数据说明

- `data/trajectories.json` 含 10 个事件点 + 6 条路线
- 4 位诗人：李白、杜甫、王维、李商隐
- 每个点有：poet、city、lat、lon、year、event
- 路线连接同诗人的相邻事件

### 可修改

- 在 `DATA` 变量里改城市/事件/坐标
- 在 `POET_COLORS` 里改诗人颜色
- 加更多诗人/路线

## 评分

见 `../common/rubric.md`。
