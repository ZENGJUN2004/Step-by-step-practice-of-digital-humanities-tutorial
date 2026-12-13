# 练习 7-A 数据说明：获取 5 类风格样本音频（CC 授权）

`7a_spectrogram_clustering.py` 默认从 `data/audio/<genre>/` 读取音频。
目录结构如下：

```
data/audio/
├── jazz/        # 爵士（2-5 首）
├── rock/        # 摇滚
├── classical/   # 古典
├── electronic/  # 电子
└── folk/        # 民谣
```

支持 `.mp3` / `.wav` / `.flac` / `.ogg`。每类放 2-5 首即可（脚本默认每类取 2 首）。

## 没有音频？直接跑合成模式

如果暂时没有真实音频，可用合成样本验证整个流程：

```bash
python 7a_spectrogram_clustering.py --synthetic
```

合成模式用不同基频/包络/音色生成"伪风格"音频，**仅用于验证代码可运行**，
不能用于真实的风格分类结论。

## 获取 CC 授权样本（免费、可合法下载）

推荐从以下开放音乐库下载（均为 CC 授权，下载后注明出处即可）：

### 1. Free Music Archive（FMA，CC0 / CC-BY）

- 地址：https://freemusicarchive.org/
- 可按流派搜索：Jazz / Rock / Classical / Electronic / Folk
- 每首歌曲页有 CC 授权声明，下载后保留署名
- 也可用其开放数据集 `fma-medium`（约 1GB，含 50k 首，CC0/CC-BY）

### 2. MusiClips / CCBF

- 地址：https://www.ccbf.fm/（CC-BY 音乐库）
- 可按流派筛选，直接下载 MP3

### 3. ccMixter（DJ 混音，CC 授权）

- 地址：https://ccmixter.org/
- 爵士/摇滚翻唱多，适合做"风格迁移"样本

### 4. 古典专用

- 地址：https://imslp.org/（IMSLP）提供乐谱（非音频），但可找到 CC 授权的演奏录音链接
- 或 https://archive.org/details/classical-music（部分 CC 授权）

### 5. 电子/民谣

- 地址：https://archive.org/ 搜 "CC0 electronic" / "CC0 folk"
- 或 https://incompetech.com/（Kevin MacLeod，CC-BY 电子/配乐）

## 命名与组织建议

- 文件名用"流派_编号"，如 `jazz_01.mp3`，方便对照
- 每类时长 30s-2min 即可（脚本会对全段取统计特征）
- 放好后运行：

```bash
pip install librosa soundfile numpy scikit-learn matplotlib
python 7a_spectrogram_clustering.py
```

## 授权注意

- 下载时核对每首的 CC 类型（CC0 / CC-BY / CC-BY-SA 等）
- CC-BY 需在报告/展示中署名作者
- 仅用于教学演示，不要用于商业发布
