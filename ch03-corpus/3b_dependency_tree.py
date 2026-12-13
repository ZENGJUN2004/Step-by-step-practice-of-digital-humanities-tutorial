#!/usr/bin/env python3
"""
Exercise 3-B: spaCy 依存句法分析（Dependency Tree）
对应教材 3.3 句法结构可视化

使用 spaCy 中文模型解析文学句子，生成依存树 displacy HTML。
无 spaCy 环境请改用 3b_dependency_tree_lite.py（离线规则版）。
用法:
    pip install spacy jieba
    python -m spacy download zh_core_web_sm
    python 3b_dependency_tree.py
    # 浏览器打开 output/dep_tree.html
"""
import sys
from pathlib import Path

try:
    import spacy
except ImportError:
    sys.exit("请先安装 spaCy: pip install spacy；或使用 3b_dependency_tree_lite.py")


# 默认句子（可替换为任意文学句子）
DEFAULT_SENTENCES = [
    "曲曲折折的荷塘上面，弥望着田田的叶子。",
    "水藻真绿，把终年贮蓄的绿色全拿出来了。",
    "这个人，也许永远不回来，也许明天就回来。",
]


def parse_sentences(nlp: spacy.Language, sentences: list[str]) -> list:
    """对每个句子做依存解析，返回 doc 列表。"""
    docs = []
    for s in sentences:
        doc = nlp(s.strip())
        docs.append(doc)
        print(f"[parse] {s}")
        for token in doc:
            if token.head == token:
                print(f"  根节点: {token.text} ({token.dep_})")
    return docs


def render_dispacy(docs: list, out_path: Path) -> None:
    """用 spaCy 内置的 displacy 生成 HTML 依存树。"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        from spacy import displacy
        html_parts = []
        for doc in docs:
            options = {"orientation": "horizontal", "label": "dep",
                       "show_labels": True, "compact": True}
            html_parts.append(displacy.render(doc, style="dep", options=options))
        page = """<!DOCTYPE html><html><head><meta charset="utf-8">
<title>依存句法树 · 练习 3-B</title>
<style>body{font-family:"Microsoft YaHei",sans-serif;max-width:900px;margin:2em auto;padding:0 1em}
.block{margin-bottom:2em;padding:1em;border:1px solid #eee;border-radius:8px}
.disp{overflow-x:auto}</style></head><body>
<h1>依存句法树 · 3-B 练习</h1><p>使用 spaCy zh_core_web_sm 模型解析。</p>
"""
        for i, part in enumerate(html_parts):
            page += f'<div class="block"><h2>句子 {i+1}</h2><div class="disp">{part}</div></div>\n'
        page += "</body></html>"
        out_path.write_text(page, encoding="utf-8")
        print(f"[displacy] saved -> {out_path}")
    except ImportError:
        print("[displacy] not available, falling back to matplotlib")
        _render_matplotlib(docs, out_path.with_suffix(".png"))


def _render_matplotlib(docs: list, out_path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        from matplotlib import font_manager
        plt.rcParams["font.family"] = font_manager.findfont("Microsoft YaHei")
    except Exception:
        pass
    fig, axes = plt.subplots(len(docs), 1, figsize=(12, 4 * len(docs)))
    if len(docs) == 1:
        axes = [axes]
    for idx, doc in enumerate(docs):
        ax = axes[idx]
        tokens = list(doc)
        for i, tok in enumerate(tokens):
            j = tok.head.i
            ax.annotate("", xy=(j, 1), xytext=(i, 0),
                        arrowprops=dict(arrowstyle="->", color="steelblue",
                                        lw=1.2, connectionstyle="arc3,rad=-0.2"))
            ax.text(i, -0.15, tok.text, ha="center", va="top", fontsize=11)
            ax.text((i + j) / 2, 0.35, tok.dep_, ha="center", fontsize=8, color="gray")
        ax.set_xlim(-0.5, len(tokens) - 0.5)
        ax.set_ylim(-0.6, 1.4)
        ax.axis("off")
    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[matplotlib] saved -> {out_path}")


def load_sentences_from_file(path: Path) -> list[str]:
    if not path.exists():
        return DEFAULT_SENTENCES
    sentences = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or (s[0].isdigit() and "." in s[:4]):
            continue
        if any(kw in s for kw in ["《", "——", "："]):
            continue
        sentences.append(s)
    return sentences or DEFAULT_SENTENCES


def main() -> None:
    sent_file = Path(__file__).parent / "data" / "sample_sentence.txt"
    sentences = load_sentences_from_file(sent_file) or DEFAULT_SENTENCES
    out_dir = Path("output")
    out_dir.mkdir(parents=True, exist_ok=True)
    print("[load] spaCy zh_core_web_sm …")
    nlp = spacy.load("zh_core_web_sm")
    docs = parse_sentences(nlp, sentences)
    render_dispacy(docs, out_dir / "dep_tree.html")
    print("\n[tip] 用浏览器打开 output/dep_tree.html 查看依存树。")


if __name__ == "__main__":
    main()
