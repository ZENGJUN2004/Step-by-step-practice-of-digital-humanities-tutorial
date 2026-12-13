# 第 7 章 音乐人文 · 练习

本章对应教材 7.1 音频特征、7.2 音乐信息检索（MIR）、7.3 音乐网络分析。
用"频谱聚类 + 合作网络"两个动手项目，建立音频特征与音乐社会网络的方法手感。

## 练习 7-A  音频频谱与音乐风格分类

- **对应内容**：7.1 音频特征、7.2 音乐信息检索
- **工具**：默认离线版 `7a_spectrogram_lite.py`（合成信号 + Goertzel 频谱 + 纯 Python KMeans）；原版 `7a_spectrogram_clustering.py` 用 librosa + sklearn
- **难度**：基础-进阶（30 分钟）

### 目标

1. 合成 5 类"伪风格"信号（基频/谐波/噪声/节奏不同）
2. 算 32 个频带能量，提取 10 个音频特征
3. 用 KMeans（k=5）聚类，按多数簇命名后与标签对比
4. 画特征散点图 + 5 张频谱图（SVG）

> 离线版验证的是流程，**不是真实音乐风格分类**：标签来自合成参数设置。
> 原版脚本保留，装好依赖并放入真实音频后可做真实分类。

### 产出物

- `output/audio_features.csv`、`output/cluster_result.csv`、`output/confusion_matrix.csv`
- `output/feature_scatter_cluster.svg` / `feature_scatter_genre.svg`
- `output/spectrum_<genre>.svg`（5 张）
- 一段分析小结（写在 `report.md`）

### 运行

```bash
# 离线版（推荐，零依赖）
python 7a_spectrogram_lite.py

# 原版（需 pip install librosa soundfile numpy scikit-learn matplotlib）
python 7a_spectrogram_clustering.py --synthetic
# 有真实音频时：python 7a_spectrogram_clustering.py
```

### 数据说明

- 离线版不读音频文件，直接用 `PROFILES` 里的参数合成信号
- 10 个特征：`band_energy, centroid, bandwidth, rolloff, zcr, rms, flatness, tempo_var, high_ratio, peak_ratio`
- 真实音频放 `data/audio/<genre>/`，获取方法见 `data/README.md`

## 练习 7-B  音乐合作网络

- **对应内容**：7.3 音乐网络分析
- **工具**：默认离线版 `7b_music_network_lite.py`（纯 Python PageRank + SVG）；原版 `7b_music_network.py` 用 networkx + matplotlib
- **难度**：基础（30 分钟）

### 目标

1. 读入 20 位爵士作曲家的 20 条合作边（`data/collaborations.csv`）
2. 用 networkx 建模无向加权合作图
3. 计算 PageRank，输出 Top-5 枢纽作曲家
4. 画合作网络图（节点大小=度数，红色=Top-5）

### 产出物

- `output/music_network.svg`（合作网络图）
- `output/pagerank_top_lite.csv` / `output/node_metrics.csv`
- 一段分析小结（写在 `report.md`）

### 运行

```bash
# 离线版（推荐，零依赖）
python 7b_music_network_lite.py

# 原版（需 pip install networkx matplotlib）
python 7b_music_network.py
```

离线版的 PageRank 与原版 CSV（`output/pagerank_top.csv`）逐位一致，可交叉验证。

### 数据说明

- `data/collaborations.csv`：`source, target, weight`（weight=合作次数/强度）
- 20 位爵士乐手，含 Miles Davis、John Coltrane、Thelonious Monk 等
- 可替换为任何流派的合作关系，保持 `source,target,weight` 三列

## 评分

见 `../common/rubric.md`。
