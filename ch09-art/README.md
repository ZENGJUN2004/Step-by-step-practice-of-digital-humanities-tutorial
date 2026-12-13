# 第 9 章 数字人文与艺术 · 练习

对应教材 9.1 数字人文视阈下的艺术研究、9.2 数字艺术史研究的工具与方法、9.3 文化遗产的保护与传承。

**依赖**：零第三方依赖。样例图为程序生成的色块图，不是画家真迹。

## 练习 9-A 风格聚类（零依赖基线）

- **对应内容**：9.1、9.2
- **工具**：Python 标准库 + `common/viz.py`（手写 PNG、KMeans、SVG 散点）
- **难度**：基础（30 分钟）

### 目标

1. 生成四类风格的合成色块图（每类 6 张，共 24 张 32×32 图）
2. 抽取 8 个颜色/纹理特征：RGB 均值、对比度、饱和度、暗色比、暖色比、边缘密度
3. 做 KMeans（k=4）聚类，与人工类别对照
4. 用多数投票解决 KMeans 簇编号与类别名的置换问题

### 运行

```bash
python 9a_style_clustering.py
```

### 产出物

- `output/samples/*.png`：24 张合成图
- `output/features.csv`：特征矩阵
- `output/cluster_result.csv`、`output/confusion_matrix.csv`、`output/cluster_label_map.csv`
- `output/cluster_scatter.svg`：前两维特征散点

### 与方案原定的差别

方案写的是 ResNet50 迁移学习 + 100 张真迹。本仓库用**颜色统计 + KMeans**做可离线运行的对照基线。两者不是同一层级的方法：前者学高层语义特征，后者只数像素。真实绘画分类请按 `data/README.md` 的路径替换为公开授权图像后重做。

## 练习 9-B 三维文物转台（参数化模型 + SVG 动画）

- **对应内容**：9.3 文化遗产的保护与传承
- **工具**：Python 标准库（OBJ 网格 + SVG 帧 + HTML 播放器）

### 运行与查看

```bash
python 9b_rotating_relic.py
# 浏览器打开 output/relic_turntable.html
```

### 产出物

- `output/relic_mesh.obj`：240 顶点 / 216 面的参数化旋转体
- `output/relic_frames/frame_01.svg` … `frame_12.svg`
- `output/relic_turntable.html`：可播放/暂停/拖动/逐帧的转台页面

### 与真实三维重建的差别

程序化旋转体不等于照片重建。真实流程见 `data/README.md`：36 张多角度照片 → Meshroom 生成点云 → Blender 补洞与贴图 → 导出 `.gltf`。本练习只演示"网格—帧—展示"这条链路。

## 评分

见 `../common/rubric.md`。
