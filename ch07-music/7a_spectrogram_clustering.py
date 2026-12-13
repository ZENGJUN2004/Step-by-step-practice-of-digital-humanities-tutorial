#!/usr/bin/env python3
"""
Exercise 7-A: 音频频谱与音乐风格分类（Mel 频谱 + KMeans）
对应教材 7.1 音频特征、7.2 音乐信息检索（MIR）

对 5 类风格（jazz/rock/classical/electronic/folk）各取若干样本，
提取 Mel 频谱 + 10 个音频特征，用 KMeans 聚类，与真实标签对比。

用法:
    pip install librosa soundfile numpy scikit-learn matplotlib
    python 7a_spectrogram_clustering.py
    # 结果在 output/（混淆矩阵图 + 散点图）

没有真实音频时（默认）：
    python 7a_spectrogram_clustering.py --synthetic
    # 用合成信号生成"伪风格"样本，验证流程可跑通
"""
import argparse
import os
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import confusion_matrix
from sklearn.preprocessing import StandardScaler

try:
    import librosa
    import soundfile as sf
except ImportError as e:
    # 记录实际导入错误，方便诊断（部分环境下 pip 装好但模块缺失）
    print(f"[warn] 音频库导入失败：{e}\n  请运行: pip install librosa soundfile")
    librosa = None
    sf = None


# 10 个特征（取每段音频统计量）
FEATURE_NAMES = [
    "mean_mel_energy",   # Mel 频谱平均能量
    "mel_centroid",      # Mel 频谱质心
    "bandwidth",         # 频谱带宽
    "rolloff",           # 频谱滚降点
    "zcr",               # 过零率均值
    "tempo_var",         # 节奏变化（近似）
    "spectral_flux",     # 频谱通量
    "rms",               # 均方根能量
    "chroma_var",        # 色度丰富度
    "harmonic_ratio",    # 谐波比（近似）
]

GENRES = ["jazz", "rock", "classical", "electronic", "folk"]


def extract_features(audio: np.ndarray, sr: int) -> np.ndarray:
    """从一段一维音频中提取 10 个特征，返回 shape (10,) 的向量。"""
    if audio.size == 0:
        return np.zeros(len(FEATURE_NAMES))

    # Mel 频谱（取整段平均）
    mel = librosa.feature.melspectrogram(
        y=audio, sr=sr, n_mels=128, hop_length=512
    )
    mel_db = librosa.power_to_db(mel, ref=np.max)
    mean_mel_energy = float(mel_db.mean())

    # 质心 / 带宽 / 滚降
    stft = np.abs(librosa.stft(audio, n_fft=2048, hop_length=512))
    centroid = librosa.feature.spectral_centroid(S=stft, sr=sr)[0].mean()
    bw = librosa.feature.spectral_bandwidth(S=stft, sr=sr)[0].mean()
    roff = librosa.feature.spectral_rolloff(S=stft, sr=sr)[0].mean()

    zcr = float(np.mean(librosa.feature.zero_crossing_rate(audio)))

    # 节奏变化：用 onset 强度包络的方差近似
    onset_env = librosa.onset.onset_strength(
        y=audio, sr=sr, hop_length=512
    )
    tempo_var = float(onset_env.var()) if len(onset_env) > 1 else 0.0

    # 频谱通量：本版本无 spectral_flux，用 onset_strength 包络替代
    flux = float(onset_env.var()) if len(onset_env) > 1 else 0.0
    rms = float(librosa.feature.rms(y=audio, frame_length=2048, hop_length=512).mean())

    chroma = librosa.feature.chroma_stft(
        y=audio, sr=sr, hop_length=512
    )
    chroma_var = float(chroma.var())

    # 谐波比：用谱平坦度的倒数近似
    spectral_flatness = float(librosa.feature.spectral_flatness(S=stft).mean())
    harmonic_ratio = 1.0 / (spectral_flatness + 1e-9)

    return np.array([
        mean_mel_energy, centroid, bw, roff, zcr,
        tempo_var, flux, rms, chroma_var, harmonic_ratio,
    ])


def load_real_audio(data_dir: Path, per_genre: int = 2):
    """
    从 data/ 读取真实音频。期望目录结构：
        data/audio/<genre>/*.mp3
    支持 .mp3/.wav/.flac。若无音频则返回空，调用方回退到合成。
    """
    if librosa is None:
        print("[audio] librosa 未安装，无法读真实音频。")
        return []

    samples = []  # (features, genre, filepath)
    for genre in GENRES:
        gdir = data_dir / "audio" / genre
        if not gdir.exists():
            print(f"[audio] 缺少 {gdir}，跳过 {genre}")
            continue
        files = sorted(
            f for f in gdir.iterdir()
            if f.suffix.lower() in (".mp3", ".wav", ".flac", ".ogg")
        )
        for f in files[:per_genre]:
            try:
                y, sr = librosa.load(str(f), sr=22050, mono=True)
                feat = extract_features(y, sr)
                samples.append((feat, genre, str(f)))
                print(f"[audio] loaded {f.name} ({genre})")
            except Exception as e:
                print(f"[audio] 读取 {f.name} 失败: {e}")
    return samples


def make_synthetic(n_per_genre: int = 4) -> list:
    """
    合成"伪风格"音频：用不同基频/包络/音色模拟 5 类风格。
    仅用于验证流程，不用于真实分类。
    """
    sr = 22050
    dur = 3.0
    t = np.linspace(0, dur, int(sr * dur))
    rng = np.random.default_rng(42)
    samples = []

    # 每类的"风格参数"
    profiles = {
        "jazz":       {"f0": 440, "harmonics": 3,  "noise": 0.05, "tempo": 2.0},
        "rock":       {"f0": 330, "harmonics": 6,  "noise": 0.40, "tempo": 3.0},
        "classical":  {"f0": 523, "harmonics": 8,  "noise": 0.02, "tempo": 1.0},
        "electronic": {"f0": 200, "harmonics": 2,  "noise": 0.15, "tempo": 4.0},
        "folk":       {"f0": 392, "harmonics": 4,  "noise": 0.08, "tempo": 1.5},
    }

    for genre, p in profiles.items():
        for _ in range(n_per_genre):
            # 基频加少量抖动
            f0 = p["f0"] * rng.uniform(0.95, 1.05)
            # 谐波叠加
            sig = np.zeros_like(t)
            for h in range(1, p["harmonics"] + 1):
                sig += np.sin(2 * np.pi * f0 * h * t) / h
            # 节奏包络
            beat = (1 + np.sin(2 * np.pi * p["tempo"] * t)) / 2
            sig = sig * beat
            # 加噪声
            sig += p["noise"] * rng.standard_normal(t.shape) * np.max(np.abs(sig))
            sig = sig / (np.max(np.abs(sig)) + 1e-9)
            feat = extract_features(sig, sr)
            samples.append((feat, genre, "synthetic"))
    return samples


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data", type=Path)
    ap.add_argument("--output", default="output", type=Path)
    ap.add_argument("--synthetic", action="store_true",
                    help="用合成样本（无真实音频时验证流程）")
    args = ap.parse_args()

    if args.synthetic:
        if librosa is None:
            print("[audio] librosa 不可用，无法生成合成样本。")
            raise SystemExit("请先 pip install librosa soundfile")
        samples = make_synthetic()
        print(f"[synthetic] 生成 {len(samples)} 条合成样本")
    else:
        samples = load_real_audio(args.data)
        if not samples:
            print("[audio] 未找到真实音频，自动回退到合成样本。")
            samples = make_synthetic()

    if len(samples) < 5:
        raise SystemExit("样本太少（<5），无法聚类。")

    X = np.array([s[0] for s in samples])
    y_true = np.array([s[1] for s in samples])

    # 标准化
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    # KMeans（k=5，对应 5 类风格）
    kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
    y_pred = kmeans.fit_predict(Xs)

    # 与真实标签对比（仅在有真实标签时）
    if not args.synthetic:
        cm = confusion_matrix(y_true, [GENRES.index(g) for g in y_true])
        # 这里简化：把真实类别映射到 0-4
        idx_true = [GENRES.index(g) for g in y_true]
        cm = confusion_matrix(idx_true, y_pred, labels=range(5))
        print("\n[confusion] 行=真实，列=预测")
        print(cm)
        acc = float(np.sum(idx_true == y_pred)) / len(idx_true)
        print(f"[accuracy] {acc:.2%}")

    # ---- 画图：2D 散点（取前 2 个主成分）----
    from sklearn.decomposition import PCA
    pca = PCA(n_components=2, random_state=42)
    X2d = pca.fit_transform(Xs)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # 散点：聚类结果
    scatter1 = axes[0].scatter(
        X2d[:, 0], X2d[:, 1],
        c=y_pred, cmap="tab10", s=60, edgecolor="k", linewidth=0.5,
    )
    axes[0].set_title("KMeans 聚类（5 类）")
    axes[0].set_xlabel("PC1")
    axes[0].set_ylabel("PC2")
    fig.colorbar(scatter1, ax=axes[0], ticks=range(5), label="cluster")

    # 散点：真实标签（合成时也有标签）
    if not args.synthetic:
        idx = [GENRES.index(g) for g in y_true]
    else:
        idx = [GENRES.index(g) for g in y_true]
    scatter2 = axes[1].scatter(
        X2d[:, 0], X2d[:, 1],
        c=idx, cmap="tab10", s=60, edgecolor="w", linewidth=0.5,
    )
    axes[1].set_title("真实风格标签（5 类）")
    for i, g in enumerate(GENRES):
        axes[1].text(0.03, 0.95 - i * 0.09, g, transform=axes[1].transAxes,
                     color=plt.cm.tab10(i), fontsize=9)
    axes[1].set_xlabel("PC1")
    axes[1].set_ylabel("PC2")

    plt.tight_layout()
    args.output.mkdir(parents=True, exist_ok=True)
    out_path = args.output / "cluster_scatter.png"
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"\n[plot] 散点图 -> {out_path}")

    # ---- 画一张 Mel 频谱示例（取第一条）----
    if not args.synthetic and samples:
        # 真实样本画频谱
        feat0, genre0, path0 = samples[0]
        y, sr = librosa.load(path0, sr=22050, mono=True)
        mel = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128, hop_length=512)
        mel_db = librosa.power_to_db(mel, ref=np.max)
        fig, ax = plt.subplots(figsize=(10, 4))
        img = librosa.display.specshow(mel_db, sr=sr, hop_length=512, x_axis="time", y_axis="mel")
        ax.set_title(f"Mel 频谱示例（{genre0}）")
        plt.colorbar(img, ax=ax, format="%+2.0f dB")
        plt.tight_layout()
        out2 = args.output / "mel_spectrogram_sample.png"
        plt.savefig(out2, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"[plot] Mel 频谱示例 -> {out2}")

    # 特征统计
    print("\n[feature stats] 各特征均值/标准差：")
    for i, name in enumerate(FEATURE_NAMES):
        print(f"  {name:18s} mean={Xs[i].mean():+.2f} std={Xs[i].std():.2f} (标准化后)")
        print(f"               raw mean={X[i].mean():.4f} raw std={X[i].std():.4f}")


if __name__ == "__main__":
    main()
