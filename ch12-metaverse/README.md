# 第 12 章 数字人文与"元宇宙"想象 · 练习

对应教材 12.1"元宇宙"概述、12.2 虚拟社区、12.3 电子游戏的"元宇宙"想象。

**依赖**：零第三方依赖。展厅为离线 HTML + SVG，不加载 Three.js CDN。

## 练习 12-A 虚拟展厅

- **对应内容**：12.2 虚拟社区
- **工具**：Python 生成 HTML，原生 JS + SVG 实现交互

### 运行与查看

```bash
python 12a_virtual_gallery.py
# 浏览器打开 output/virtual_gallery.html
```

### 交互

- 点击展品：右侧面板显示标题、时代与说明
- 左右方向键或按钮：切换三个视角
- 展品数据来自 `data/exhibits.json`，可直接编辑替换

### 与 Three.js 版本的差别

本展厅是 2.5D SVG 场景，没有真实三维透视与自由视角。Three.js 版需联网加载库文件并编写相机控制；本版优先保证离线可运行与代码可读。若要升级，把 `exhibits.json` 换成 `.gltf` 模型列表即可复用展品说明部分。

## 练习 12-B 数字文物扫描流程

- **对应内容**：12.1 数字孪生
- **工具**：Python 标准库（SVG 模拟帧 + OBJ 网格）

### 运行

```bash
python 12b_3d_scan.py
```

### 产出物

- `output/scan_photos/photo_01.svg` … `photo_12.svg`：12 个模拟采集视角
- `output/scan_contact_sheet.svg`：接触表
- `output/fragment_mesh.obj`：80 顶点 / 64 面的程序化陶片网格

### 重要说明

模拟帧与程序化网格**不是照片三维重建**。真实流程（36+ 张照片 → Meshroom 点云 → Blender 贴图 → `.gltf`）见 `data/README.md`。

## 评分

见 `../common/rubric.md`。
