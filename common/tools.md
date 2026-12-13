# 工具速查表

## 两类运行环境

本仓库的练习脚本分两种，运行前先看章节 README 的"依赖"一行：

1. **零依赖脚本**（第 8–15 章新增部分）：只用 Python 标准库，部分用到已预装的 `numpy` / `networkx`。直接 `python 脚本名.py` 即可。
2. **需第三方库的脚本**（第 2–7 章早期实现）：需要 `jieba` / `matplotlib` / `gensim` / `librosa` 等。在联网环境执行 `pip install -r ../common/requirements.txt` 后运行。

## 常用命令

```bash
# 查看某章产出物
ls <章节目录>/output

# 零依赖脚本（示例）
python 10a_history_network.py

# 需依赖脚本（示例）
python 2a_text_mining.py --corpus data/hongloumeng_80.txt

# 校验 CSV 编码
python -c "import csv;print(list(csv.reader(open('output/a.csv',encoding='utf-8-sig')))[:2])"
```

## 依赖清单（早期脚本）

见 `common/requirements.txt`。国内环境可加镜像：

```bash
pip install -r common/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 无依赖可视化

`common/viz.py` 提供纯标准库图表函数，输出 SVG（浏览器打开）与 PNG：

| 函数 | 用途 |
|------|------|
| `svg_line` | 折线图（多条系列） |
| `svg_bar` | 柱状图 |
| `svg_scatter` | 散点图 |
| `svg_network` | 网络图 |
| `png_heatmap` | 热力图 PNG |
| `write_csv` / `read_csv` | 带 BOM 的 CSV 读写 |
| `kmeans` | 纯 Python KMeans 聚类 |

## 数据来源与授权红线

- 只用公开领域或 CC 授权数据；在 `data/README.md` 写明来源、链接、授权。
- 网络抓取遵守 `robots.txt`，设置请求间隔，保留署名。
- 不绕过登录墙、付费墙或反爬机制。
- 涉及个人信息的数据必须脱敏或改用模拟数据。

## 中文图表字体

- SVG：在浏览器打开，字体由系统提供（Windows 用"微软雅黑/黑体"），无需额外配置。
- 早期 matplotlib 脚本：若报 `Glyph missing from font(s) DejaVu Sans`，在脚本开头加：

```python
import matplotlib
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
matplotlib.rcParams["axes.unicode_minus"] = False
```
