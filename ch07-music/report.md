# 第 7 章 练习报告

> 本章两个练习均已用离线版脚本实际运行：`7a_spectrogram_lite.py`、`7b_music_network_lite.py`。
> 原版依赖 librosa / sklearn / networkx / matplotlib，未运行；7-B 的 PageRank 与仓库原有 CSV 逐位一致。

## 练习 7-A 音频频谱与风格聚类

- **数据**：合成信号，5 类风格 × 4 条样本 = 20 条；每类按基频、谐波数、噪声强度、节奏速度设定
- **特征**：Goertzel 算法算 32 个频带能量，提取 10 个统计量
- **聚类**：纯 Python KMeans（k=5，种子 42），按多数簇命名
- **产出物**：`output/audio_features.csv`、`output/cluster_result.csv`、`output/confusion_matrix.csv`、`output/feature_scatter_*.svg`、`output/spectrum_*.svg`

### 实测结果

- 簇大小：4 / 8 / 4 / 3 / 1
- 多数簇命名准确率：13/20 = 65%
- 混淆集中在 jazz：folk 有 3 条、classical 有 2 条被判成 jazz（见 `output/confusion_matrix.csv`）

### 分析小结

65% 这个数字不能当作音乐风格识别的成绩。合成信号的标签与特征来自同一组参数， folk 与 jazz 的基频只差 48 Hz（392 对 440），谐波数差 1（4 对 3），噪声强度都低于 0.1，它们在特征空间里本来就靠得近。聚类把这两类混在一起，说明方法对参数相近的样本缺乏分辨力——这是数据设定导致的，不是算法失效。

随机簇编号不等于类别编号。本次按"簇内多数真实标签"给簇命名后再算准确率；若直接把簇 0 当 jazz，会把标签置换误判成分类错误。第 9 章绘画聚类用同一方法处理。

原版的十个特征里有 chroma 均值与节拍方差，离线版换成频带能量比与频谱平坦度，两者口径不同。离线版的"频谱"是 32 个频带的 Goertzel 能量，不是 Mel 频谱；频谱 SVG 展示的是这条简化曲线。要看真实梅尔频谱，需用原版并准备真实音频。

若扩展到 20 类、每类 50 首，需要补充 MFCC 低阶系数、节拍直方图、频谱对比度等维度。仅靠能量与过零率，类间重叠会很大；标准化也不能省，否则欧氏距离会被大数值特征主导。

## 练习 7-B 音乐合作网络

- **数据**：`data/collaborations.csv`，20 位爵士乐手、20 条合作边，权重和 112
- **加权度 Top-4**：Herbie Hancock 23、John Coltrane 22、Miles Davis 20、Thelonious Monk 20
- **PageRank Top-5**（纯 Python 迭代，α=0.85）：John Coltrane 0.0853、Miles Davis 0.0833、Herbie Hancock 0.0792、Thelonious Monk 0.0740、Charlie Parker 0.0664
- **交叉验证**：五个分值与原版 `output/pagerank_top.csv` 完全一致
- **产出物**：`output/music_network.svg`、`output/pagerank_top_lite.csv`、`output/node_metrics.csv`

### 结果说明

两个排序不一致。Herbie Hancock 加权度最高（23），PageRank 排第三（0.0792）；John Coltrane 加权度第二（22），PageRank 第一（0.0853）。加权度只累加边权，PageRank 还计邻居的重要性——Coltrane 连接的节点整体权重更高，排名因此上升。判断"影响力"时选哪个指标，会直接改变结论。

Miles Davis 与 Thelonious Monk 加权度同为 20，PageRank 分别为 0.0833 和 0.0740；接近中心性分别是 0.1638 和 0.2065。三个指标给出三种排序，度数不能替代中心性。若要把结论写成"Miles Davis 更有影响力"，必须说明依据的是 PageRank 而非合作次数或接近中心性。

数据只有 20 条边，排名对边权变化敏感，删一条高权重边就可能改变前三名。结论只适用于这份样例，不能外推到整个爵士乐史。

若把 `weight` 从"合作次数"改成"票房/销量"，边的含义会变：合作是双向社会关系，销量更接近单向资源流动，图模型可能要改成有向图。加入时间维度的最简做法是为每条边加 `year` 字段，按年代生成快照图，比较中心性排名的变化——静态图说不出"风格演化"。

## 与原版工具的口径差异

| 项目 | 原版 | 本版（已运行） |
|------|------|----------------|
| 音频 | librosa 读真实音频 | math 合成信号，Goertzel 算频带 |
| 频谱 | Mel 频谱图 | 32 频带能量柱状图 |
| 聚类 | sklearn KMeans + PCA | 纯 Python KMeans，取特征 1/2 作图 |
| 网络 | networkx + matplotlib PNG | 纯 Python PageRank + SVG |

## 自评表

| 维度 | 自评分 | 依据 |
|------|--------|------|
| 完成度 | 26/30 | 两个练习均运行并产出 CSV/SVG；7-A 用合成数据 |
| 进阶/自主选题 | 6/20 | 未下载真实音频，未做 20 类扩展 |
| 展示质量 | 16/20 | 有散点图、5 张频谱图与网络图；频谱为简化口径 |
| 反思小结 | 19/20 | 解释 65% 的成因，对比度数与三种中心性 |
| 可复现 | 10/10 | 脚本零依赖，固定种子，数据随仓库 |
| **合计** | **77/100** | |
