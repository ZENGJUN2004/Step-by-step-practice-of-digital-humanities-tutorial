#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""练习 7-A：音频频谱与风格聚类（离线轻量版）。

原版依赖 librosa / numpy / sklearn / matplotlib。本版：
  - 用标准库 math 合成 5 类"伪风格"信号（基频+谐波+噪声+节奏包络）
  - 用 Goertzel 算法算 32 个频带能量，提取 10 个特征
  - 用 common/viz.py 的纯 Python KMeans 聚类，输出 SVG 图表

这是流程演示，不是真实音乐分类：合成信号的标签来自参数设定。
用法：python 7a_spectrogram_lite.py
"""
from __future__ import annotations

import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import viz

SR = 8000
DUR = 1.5
N = int(SR * DUR)
GENRES = ["jazz", "rock", "classical", "electronic", "folk"]
PROFILES = {
    "jazz":       {"f0": 440, "harmonics": 3, "noise": 0.05, "tempo": 2.0},
    "rock":       {"f0": 330, "harmonics": 6, "noise": 0.40, "tempo": 3.0},
    "classical":  {"f0": 523, "harmonics": 8, "noise": 0.02, "tempo": 1.0},
    "electronic": {"f0": 200, "harmonics": 2, "noise": 0.15, "tempo": 4.0},
    "folk":       {"f0": 392, "harmonics": 4, "noise": 0.08, "tempo": 1.5},
}
FEATURE_NAMES = ["band_energy", "centroid", "bandwidth", "rolloff", "zcr",
                 "rms", "flatness", "tempo_var", "high_ratio", "peak_ratio"]
BANDS = 32
COLORS = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad", "#d35400"]


def synthesize(genre: str, f0: float, rng: random.Random) -> tuple[list[float], list[float]]:
    p = PROFILES[genre]
    sig, env = [], []
    for i in range(N):
        t = i / SR
        wave = sum(math.sin(2 * math.pi * f0 * h * t) / h
                   for h in range(1, p["harmonics"] + 1))
        beat = (1 + math.sin(2 * math.pi * p["tempo"] * t)) / 2
        v = wave * beat + p["noise"] * rng.gauss(0, 1) * (1 if wave else 0)
        sig.append(v)
        env.append(abs(v))
    peak = max(abs(v) for v in sig) or 1.0
    return [v / peak for v in sig], env


def goertzel(sig: list[float], freq: float) -> float:
    """单频能量（Goertzel），复杂度 O(N)。"""
    w = 2 * math.pi * freq / SR
    coeff = 2 * math.cos(w)
    s1 = s2 = 0.0
    for x in sig:
        s0 = x + coeff * s1 - s2
        s2, s1 = s1, s0
    return math.sqrt(max(0.0, s1 * s1 + s2 * s2 - coeff * s1 * s2)) / N


def spectrum(sig: list[float]) -> list[float]:
    return [goertzel(sig, (b + 1) * SR / (2 * BANDS)) for b in range(BANDS)]


def features(sig: list[float], env: list[float]) -> list[float]:
    sp = spectrum(sig)
    total = sum(sp) or 1.0
    weights = [(b + 1) for b in range(BANDS)]
    centroid = sum(w * e for w, e in zip(weights, sp)) / total
    variance = sum(((w - centroid) ** 2) * e for w, e in zip(weights, sp)) / total
    bandwidth = math.sqrt(variance)
    cum, rolloff = 0.0, BANDS
    for b, e in enumerate(sp):
        cum += e
        if cum >= 0.85 * total:
            rolloff = b + 1
            break
    zcr = sum(1 for a, b in zip(sig, sig[1:]) if (a >= 0) != (b >= 0)) / len(sig)
    rms = math.sqrt(sum(v * v for v in sig) / len(sig))
    # 谱平坦度：几何均值 / 算术均值（加平滑项避免 0）
    geo = math.exp(sum(math.log(e + 1e-12) for e in sp) / BANDS)
    flatness = geo / (total / BANDS + 1e-12)
    window = max(1, N // 50)
    chunk = [sum(env[i:i + window]) / len(env[i:i + window])
             for i in range(0, N - window, window)]
    mean_env = sum(chunk) / len(chunk) or 1.0
    tempo_var = sum((c - mean_env) ** 2 for c in chunk) / len(chunk) / (mean_env ** 2)
    high_ratio = sum(sp[BANDS // 2:]) / total
    peak_ratio = max(sp) / total
    return [total, centroid, bandwidth, rolloff, zcr, rms,
            flatness, tempo_var, high_ratio, peak_ratio]


def standardize(mat: list[list[float]]) -> list[list[float]]:
    dim = len(mat[0])
    means = [sum(r[j] for r in mat) / len(mat) for j in range(dim)]
    stds = []
    for j in range(dim):
        var = sum((r[j] - means[j]) ** 2 for r in mat) / len(mat)
        stds.append(math.sqrt(var) or 1.0)
    return [[(r[j] - means[j]) / stds[j] for j in range(dim)] for r in mat]


def main() -> None:
    rng = random.Random(42)
    samples = []
    for genre in GENRES:
        for _ in range(4):
            f0 = PROFILES[genre]["f0"] * rng.uniform(0.95, 1.05)
            sig, env = synthesize(genre, f0, rng)
            samples.append((features(sig, env), genre, spectrum(sig)))
    print(f"[synthetic] {len(samples)} 条样本 / {len(GENRES)} 类风格 / {BANDS} 频带")

    raw = [s[0] for s in samples]
    labels = [s[1] for s in samples]
    X = standardize(raw)
    pred, centers = viz.kmeans(X, k=5, seed=42, iters=50)

    # 按多数簇给簇命名，避免标签置换造成的假低准确率
    mapping = {}
    for c in range(5):
        votes = Counter(labels[i] for i in range(len(labels)) if pred[i] == c)
        mapping[c] = votes.most_common(1)[0][0] if votes else "?"
    named = [mapping[c] for c in pred]
    correct = sum(1 for a, b in zip(labels, named) if a == b)
    acc = correct / len(labels)

    out = Path("output")
    viz.ensure_dir(out)
    viz.write_csv(out / "audio_features.csv",
                  ["genre"] + FEATURE_NAMES,
                  [[g] + [round(v, 5) for v in f] for f, g, _ in samples])
    viz.write_csv(out / "cluster_result.csv",
                  ["sample", "genre", "cluster", "cluster_label"],
                  [[i, g, pred[i], mapping[pred[i]]]
                   for i, (_, g, _) in enumerate(samples)])

    # 混淆矩阵：行=真实，列=簇标签
    matrix = [[sum(1 for a, b in zip(labels, named) if a == g and b == p)
               for p in GENRES] for g in GENRES]
    viz.write_csv(out / "confusion_matrix.csv",
                  ["gold\\pred"] + GENRES,
                  [[g] + matrix[i] for i, g in enumerate(GENRES)])
    viz.write_csv(out / "evaluation.csv", ["metric", "value"],
                  [["样本数", len(samples)], ["频带数", BANDS],
                   ["簇数", 5], ["多数簇命名准确率", round(acc, 4)]])

    # 散点：特征 1、2（聚类结果 / 真实标签）
    for suffix, labs in (("cluster", [f"簇{p+1}" for p in pred]), ("genre", labels)):
        pts = [(X[i][1], X[i][2], labs[i],
                COLORS[GENRES.index(labs[i]) % 5] if suffix == "genre"
                else COLORS[pred[i] % 5]) for i in range(len(X))]
        viz.svg_scatter(out / f"feature_scatter_{suffix}.svg",
                        f"音频特征散点（按{'簇' if suffix=='cluster' else '风格'}着色）",
                        pts, "特征1（标准化）", "特征2（标准化）")

    # 每类一条频谱柱状图
    for gi, genre in enumerate(GENRES):
        idx = next(i for i, (_, g, _) in enumerate(samples) if g == genre)
        viz.svg_bar(out / f"spectrum_{genre}.svg", f"{genre} 合成信号频谱（示例）",
                    [str(b + 1) for b in range(BANDS)],
                    [round(v, 5) for v in samples[idx][2]],
                    "频带序号", "能量", width=900, height=400)

    print(f"[cluster] 簇大小 {[sum(1 for p in pred if p==c) for c in range(5)]}")
    print(f"[eval] 多数簇命名准确率 {correct}/{len(labels)} = {acc:.1%}")
    print("[out] audio_features.csv / cluster_result.csv / confusion_matrix.csv / "
          "feature_scatter_*.svg / spectrum_*.svg")


if __name__ == "__main__":
    main()
