/* 《数字人文教程》步步练 · 介绍性 PPT 生成脚本
 * 主题：靛青人文 (Indigo + Paper + Jade)
 * 16:9 · 14 张幻灯片
 */
const pptxgen = require("pptxgenjs");
const path = require("path");

// ============================================================
// 配色方案
// ============================================================
const C = {
  ink:    "0F172A",   // 深夜蓝（封面底）
  indigo: "1E2761",   // 靛青（主色·标题）
  slate:  "334155",   // 岩板灰（次标题）
  paper:  "F5F1E8",   // 米白纸（内容底）
  offwhite: "FAF9F6", // 近白（卡片）
  jade:   "5EEAD4",   // 青绿（数据/科技）
  violet: "818CF8",   // 淡紫（人文）
  amber:  "FBBF24",   // 琥珀（亮点）
  rose:   "F472B6",   // 玫粉（强调）
  text:   "1E293B",   // 深墨（正文）
  light:  "F8FAFC",   // 浅白（深底上的字）
  muted:  "64748B",   // 灰调（注释）
  line:   "CBD5E1",   // 细线分隔
};

// ============================================================
// 幻灯片尺寸
// ============================================================
const SLIDE_W = 10;
const SLIDE_H = 5.625;
const MARGIN = 0.55;
const CX = MARGIN;
const CY = MARGIN;
const CW = SLIDE_W - MARGIN * 2;  // 8.9"
const CH = SLIDE_H - MARGIN * 2;  // 4.525"
const MX = SLIDE_W / 2;

// ============================================================
// 容器系统（文本防溢出 + 相对坐标）
// ============================================================
function createVirtualNode(type, data, px = 0, py = 0) {
  const opts = data.opts || {};
  const node = { type, data, ax: px + (opts.x || 0), ay: py + (opts.y || 0), w: opts.w || 0, h: opts.h || 0, ch: [] };
  node.addShape = (t, o = {}) => { const c = createVirtualNode("shape", { shapeType: t, opts: o }, node.ax, node.ay); node.ch.push(c); return c; };
  node.addText = (t, o = {}) => { const c = createVirtualNode("text", { text: t, opts: { fit: "shrink", ...o } }, node.ax, node.ay); node.ch.push(c); return c; };
  node.addImage = (o = {}) => { const c = createVirtualNode("image", { opts: o }, node.ax, node.ay); node.ch.push(c); return c; };
  node.addChart = (t, d, o = {}) => { data._chart = { type: t, data: d, opts: o }; return node; };
  node.renderInto = (rs, pr) => {
    const a = { ...node.data.opts, x: node.ax, y: node.ay };
    if (node.type === "shape") rs.addShape(node.data.shapeType, a);
    else if (node.type === "text") rs.addText(node.data.text, a);
    else if (node.type === "image") rs.addImage(a);
    else if (node.data._chart) rs.addChart(node.data._chart.type, node.data._chart.data, a);
    node.ch.forEach(c => c.renderInto(rs, pr));
  };
  return node;
}

function wrapSlide(rs, pr) {
  const slide = {
    _real: rs, _pr: pr, ch: [],
    set background(v) { rs.background = v; },
    addShape(t, o = {}) { const n = createVirtualNode("shape", { shapeType: t, opts: o }); this.ch.push(n); return n; },
    addText(t, o = {}) { const n = createVirtualNode("text", { text: t, opts: { fit: "shrink", ...o } }); this.ch.push(n); return n; },
    addImage(o = {}) { const n = createVirtualNode("image", { opts: o }); this.ch.push(n); return n; },
    addChart(t, d, o = {}) { rs.addChart(t, d, o); },
    render() { this.ch.forEach(c => c.renderInto(this._real, this._pr)); }
  };
  return slide;
}

// ============================================================
// 辅助函数
// ============================================================
const ffTitle = { fontFace: "Georgia", color: C.indigo, bold: true };
const ffCover = { fontFace: "Georgia", color: C.light, bold: true };
const ffBody = { fontFace: "Microsoft YaHei", color: C.text };
const ffBodyL = { fontFace: "Microsoft YaHei", color: C.light };
const ffMuted = { fontFace: "Microsoft YaHei", color: C.muted };

function card(slide, { x, y, w, h, fill = C.offwhite, line = C.line, radius = 0.12, shadow = true }) {
  const bg = slide.addShape("roundRect", { x, y, w, h, fill: { color: fill }, line: { color: line, width: 1.5 }, rectRadius: radius });
  return bg;
}

function accLine(slide, x1, y, x2, color = C.jade, w = 0.04) {
  slide.addShape("rect", { x: x1, y: y, w: x2 - x1, h: w, fill: { color }, line: { color } });
}

function iconDot(slide, x, y, color = C.jade, size = 0.35, text = "", textColor = C.light) {
  const d = slide.addShape("ellipse", { x, y, w: size, h: size, fill: { color }, line: { color } });
  if (text) d.addText(text, { x: 0, y: 0, w: size, h: size, fontSize: size * 0.6, bold: true, color: textColor, align: "center", valign: "middle", fontFace: "Calibri" });
  return d;
}

// ============================================================
// 主程序
// ============================================================
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.author = "《数字人文教程》步步练";
pres.title = "数字人文步步练 · 介绍";

const ASSETS = path.join(__dirname, "pptx-assets");

// ---------- Slide 1: Cover ----------
(function slide1() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.ink };
  // 装饰斜线
  s.addShape("rect", { x: 7.2, y: 0, w: 2.8, h: 5.625, fill: { color: C.indigo, transparency: 25 }, line: { color: C.indigo } });
  // 色条
  s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.12, fill: { color: C.jade }, line: { color: C.jade } });
  s.addShape("rect", { x: 0, y: 5.5, w: 10, h: 0.12, fill: { color: C.amber }, line: { color: C.amber } });
  // 左侧竖线
  s.addShape("rect", { x: CX, y: 1.6, w: 0.08, h: 1.8, fill: { color: C.jade }, line: { color: C.jade } });

  s.addText("《数字人文教程》", { x: CX + 0.25, y: 1.3, w: 8, h: 0.8, fontSize: 32, ...ffCover, charSpacing: 2.5 });
  s.addText("步步练", { x: CX + 0.25, y: 2.0, w: 8, h: 0.8, fontSize: 44, ...ffCover, color: C.jade, charSpacing: 4 });
  s.addText("与教材第 2-15 章配套的可交互练习项目", { x: CX + 0.25, y: 2.85, w: 8, h: 0.45, fontSize: 16, ...ffBodyL, color: C.violet, charSpacing: 1.5 });

  // 底部项目元信息
  const metaY = 4.4;
  const items = [["14", "章节"], ["27", "练习"], ["221", "产出物"], ["4", "综合项目"], ["81", "可视化步骤"]];
  items.forEach((it, i) => {
    const x = CX + i * 1.68;
    s.addText(it[0], { x, y: metaY, w: 1.6, h: 0.5, fontSize: 22, bold: true, color: C.jade, fontFace: "Georgia", align: "center" });
    s.addText(it[1], { x, y: metaY + 0.48, w: 1.6, h: 0.3, fontSize: 10, color: C.light, align: "center", fontFace: "Microsoft YaHei" });
  });

  s.addText("零依赖 · 离线可用 · file:// 双击即用", { x: CX, y: 5.15, w: 8, h: 0.35, fontSize: 10, color: C.muted, fontFace: "Calibri", align: "center" });
  s.render();
})();

// ---------- Slide 2: 目录 ----------
(function slide2() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.indigo }, line: { color: C.indigo } });
  s.addText("目录 Contents", { x: CX, y: 0.2, w: 8, h: 0.55, fontSize: 26, ...ffCover });
  s.addText("六大板块 · 从定位到使用", { x: CX, y: 0.55, w: 8, h: 0.3, fontSize: 11, color: C.violet, fontFace: "Calibri" });

  // 6 个板块卡片
  const blocks = [
    { n: "01", t: "项目定位", d: "教材配套 · 真实可复现", c: C.jade },
    { n: "02", t: "内容体系", d: "14 章 · 27 练习 · 221 产物", c: C.violet },
    { n: "03", t: "学习路径", d: "分步练习 → 综合贯通", c: C.amber },
    { n: "04", t: "步骤实验室", d: "81 步可视化 · 14 种渲染器", c: C.rose },
    { n: "05", t: "综合项目", d: "4 大数据流 · 真实执行", c: C.jade },
    { n: "06", t: "平台与使用", d: "架构 · 特色 · 环境", c: C.indigo },
  ];
  const cardW = 2.7, cardH = 1.4, gap = 0.35;
  const startX = (10 - (cardW * 3 + gap * 2)) / 2;
  const row1Y = 1.25, row2Y = row1Y + cardH + 0.3;
  blocks.forEach((b, i) => {
    const r = Math.floor(i / 3), c = i % 3;
    const x = startX + c * (cardW + gap), y = r === 0 ? row1Y : row2Y;
    const bg = s.addShape("roundRect", { x, y, w: cardW, h: cardH, fill: { color: C.offwhite }, line: { color: b.c, width: 2 }, rectRadius: 0.15 });
    s.addShape("rect", { x: x + 0.1, y: y + 0.1, w: 0.06, h: cardH - 0.2, fill: { color: b.c }, line: { color: b.c } });
    bg.addText(b.n, { x: 0.25, y: 0.12, w: 1.2, h: 0.45, fontSize: 22, bold: true, color: b.c, fontFace: "Georgia" });
    bg.addText(b.t, { x: 0.25, y: 0.55, w: cardW - 0.4, h: 0.4, fontSize: 18, ...ffTitle });
    bg.addText(b.d, { x: 0.25, y: 0.95, w: cardW - 0.4, h: 0.35, fontSize: 11, ...ffMuted });
  });
  s.render();
})();

// ---------- Slide 3: 项目定位 ----------
(function slide3() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  // Header
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.jade }, line: { color: C.jade } });
  s.addText("01  项目定位与核心理念", { x: CX + 0.15, y: 0.25, w: 7, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("《数字人文教程》第 2–15 章配套练习项目", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  // 4 大卖点
  const feats = [
    { icon: "◆", t: "教材联动", d: "与教材 14 章内容一一对应，练习编号即教材章号", c: C.jade },
    { icon: "▶", t: "30 分钟跑出结果", d: "每项练习有零依赖 lite.py，默认脚本开箱即用", c: C.violet },
    { icon: "❖", t: "真实数据可复现", d: "数据来源公开授权 · 产出物可展示可互评", c: C.amber },
    { icon: "◇", t: "离线不联网", d: "纯本地 Python + HTML，file:// 双击即可运行", c: C.rose },
  ];
  const fY = 1.4, fH = 3.6, fW = (CW - 0.6) / 2;
  feats.forEach((f, i) => {
    const r = Math.floor(i / 2), c = i % 2;
    const x = CX + c * (fW + 0.6 / 2), y = fY + r * (fH / 2 + 0.1);
    const b = s.addShape("roundRect", { x, y, w: fW, h: fH / 2 - 0.1, fill: { color: C.offwhite }, line: { color: C.line }, rectRadius: 0.12 });
    // 图标圆点
    const d0 = b.addShape("ellipse", { x: 0.25, y: 0.25, w: 0.7, h: 0.7, fill: { color: f.c }, line: { color: f.c } });
    d0.addText(f.icon, { x: 0, y: 0, w: 0.7, h: 0.7, fontSize: 18, color: C.light, bold: true, align: "center", valign: "middle" });
    b.addText(f.t, { x: 1.1, y: 0.25, w: fW - 1.3, h: 0.5, fontSize: 16, bold: true, ...ffTitle });
    b.addText(f.d, { x: 1.1, y: 0.75, w: fW - 1.3, h: 0.7, fontSize: 11, ...ffBody });
  });
  s.render();
})();

// ---------- Slide 4: 内容体系数据概览 ----------
(function slide4() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.violet }, line: { color: C.violet } });
  s.addText("02  内容体系", { x: CX + 0.15, y: 0.25, w: 7, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("从文本挖掘到文艺创作 · 14 个领域全覆盖", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  // 4 大数字
  const stats = [
    { n: "14", u: "章节", d: "覆盖人文 14 个子领域", c: C.indigo },
    { n: "27", u: "练习项目", d: "每项独立可运行可展示", c: C.jade },
    { n: "221", u: "产出物文件", d: "SVG / HTML / CSV / JSON", c: C.violet },
    { n: "81", u: "可视化步骤", d: "步骤实验室的交互步骤", c: C.amber },
  ];
  const sY = 1.2, sH = 1.7;
  stats.forEach((st, i) => {
    const x = CX + i * 2.275;
    const b = s.addShape("roundRect", { x, y: sY, w: 2.1, h: sH, fill: { color: st.c, transparency: 85 }, line: { color: st.c, width: 2 }, rectRadius: 0.15 });
    b.addText(st.n, { x: 0, y: 0.1, w: 2.1, h: 0.9, fontSize: 44, bold: true, color: st.c, fontFace: "Georgia", align: "center" });
    b.addText(st.u, { x: 0, y: 1.0, w: 2.1, h: 0.35, fontSize: 14, bold: true, ...ffTitle, align: "center" });
    b.addText(st.d, { x: 0.1, y: 1.35, w: 1.9, h: 0.3, fontSize: 9, ...ffMuted, align: "center" });
  });

  // 章节分布图（文字列表）
  // 3 列布局（5+5+4）
  s.addText("14 章练习分布", { x: CX, y: 3.05, w: 4, h: 0.3, fontSize: 13, bold: true, ...ffTitle });
  const chapters = [
    ["02 文本挖掘", C.jade], ["03 语料库", C.jade], ["04 文学", C.jade], ["05 地理", C.violet],
    ["06 哲学", C.violet], ["07 音乐", C.violet], ["08 新闻", C.amber], ["09 艺术", C.amber],
    ["10 历史", C.amber], ["11 传播", C.rose], ["12 元宇宙", C.rose], ["13 文艺创作", C.rose],
    ["14 伦理", C.indigo], ["15 出版", C.indigo],
  ];
  const ccW = (CW - 0.4) / 3, ccH = 0.42;
  const ccY = 3.4;
  chapters.forEach((ch, i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = CX + col * (ccW + 0.2);
    const y = ccY + row * ccH;
    if (y + ccH > 5.5) return;
    const item = s.addShape("roundRect", { x, y, w: ccW, h: ccH - 0.08, fill: { color: C.offwhite }, line: { color: ch[1], width: 1 }, rectRadius: 0.06 });
    item.addShape("rect", { x: 0, y: 0, w: 0.06, h: ccH - 0.08, fill: { color: ch[1] }, line: { color: ch[1] } });
    item.addText(ch[0], { x: 0.12, y: 0, w: ccW - 0.2, h: ccH - 0.08, fontSize: 9, ...ffBody, valign: "middle" });
  });
  s.render();
})();

// ---------- Slide 5: 学习路径 ----------
(function slide5() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.amber }, line: { color: C.amber } });
  s.addText("03  学习路径：从分步到综合", { x: CX + 0.15, y: 0.25, w: 8, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("两阶段递进设计 · 先拆后合", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  // 左：分步学习
  const LY = 1.3, LW = 4.0, RW = 4.0, gap = 0.3, arrowW = 0.6;
  const totalW = LW + gap + arrowW + gap + RW;
  const LX = (SLIDE_W - totalW) / 2;
  const leftBg = s.addShape("roundRect", { x: LX, y: LY, w: LW, h: 3.8, fill: { color: C.offwhite }, line: { color: C.jade, width: 2 }, rectRadius: 0.15 });
  leftBg.addShape("rect", { x: 0, y: 0, w: LW, h: 0.6, fill: { color: C.jade }, line: { color: C.jade } });
  leftBg.addText("第一阶段 · 分步练习", { x: 0.2, y: 0.08, w: LW - 0.4, h: 0.45, fontSize: 15, bold: true, color: C.light, fontFace: "Microsoft YaHei" });
  leftBg.addText("逐项击破工具原理", { x: 0.2, y: 0.65, w: LW - 0.4, h: 0.35, fontSize: 12, ...ffTitle });
  const leftItems = [
    "14 章独立练习，每章 1–2 项",
    "每项拆成 3–4 个小练习步骤",
    "步骤实验室可视化每步",
    "30 分钟跑出第一版结果",
    "SVG / HTML / CSV 产出",
  ];
  leftItems.forEach((t, i) => {
    leftBg.addText([{ text: "● ", options: { color: C.jade, bold: true } }, { text: t }],
      { x: 0.25, y: 1.1 + i * 0.43, w: LW - 0.5, h: 0.38, fontSize: 10.5, ...ffBody });
  });

  // 中间箭头
  const ax = LX + LW + gap;
  s.addShape("chevron", { x: ax, y: LY + 1.65, w: arrowW, h: 0.5, fill: { color: C.amber }, line: { color: C.amber } });
  s.addText("贯通", { x: ax, y: LY + 2.15, w: arrowW, h: 0.3, fontSize: 9, bold: true, color: C.amber, align: "center", fontFace: "Calibri" });

  // 右：综合项目
  const RX = ax + arrowW + gap;
  const rightBg = s.addShape("roundRect", { x: RX, y: LY, w: RW, h: 3.8, fill: { color: C.offwhite }, line: { color: C.violet, width: 2 }, rectRadius: 0.15 });
  rightBg.addShape("rect", { x: 0, y: 0, w: RW, h: 0.6, fill: { color: C.violet }, line: { color: C.violet } });
  rightBg.addText("第二阶段 · 综合训练", { x: 0.2, y: 0.08, w: RW - 0.4, h: 0.45, fontSize: 16, bold: true, color: C.light, fontFace: "Microsoft YaHei" });
  rightBg.addText("把多个工具串成一条数据流", { x: 0.2, y: 0.65, w: RW - 0.4, h: 0.35, fontSize: 12, ...ffTitle });
  const rightItems = [
    "4 个综合项目 · 覆盖红学/诗歌/新闻/文物",
    "每个项目 = 5–8 个练习工具的串联调用",
    "上一步输出 = 下一步输入",
    "自动生成研究报告 + 可逛数字展厅",
    "小组作业推荐方案",
  ];
  rightItems.forEach((t, i) => {
    rightBg.addText([{ text: "◆ ", options: { color: C.violet, bold: true } }, { text: t }],
      { x: 0.25, y: 1.1 + i * 0.43, w: RW - 0.5, h: 0.38, fontSize: 11, ...ffBody });
  });

  s.render();
})();

// ---------- Slide 6: 步骤实验室 ----------
(function slide6() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.rose }, line: { color: C.rose } });
  s.addText("04  步骤实验室 · 可视化引擎", { x: CX + 0.15, y: 0.25, w: 8, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("把 27 项练习拆成 81 个交互式步骤", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  // 左：核心数据
  const LX = CX, LY = 1.3;
  const bigNums = [
    { n: "27", u: "练习项目", d: "逐项拆解", c: C.jade },
    { n: "81", u: "交互步骤", d: "每步可单步推进", c: C.violet },
    { n: "14", u: "可视化渲染器", d: "tokens / bars / network / tree ...", c: C.amber },
  ];
  bigNums.forEach((bn, i) => {
    const x = LX, y = LY + i * 1.05;
    const b = s.addShape("roundRect", { x, y, w: 4.0, h: 0.9, fill: { color: bn.c, transparency: 85 }, line: { color: bn.c, width: 1.5 }, rectRadius: 0.12 });
    b.addText(bn.n, { x: 0.2, y: 0.1, w: 1.3, h: 0.7, fontSize: 32, bold: true, color: bn.c, fontFace: "Georgia" });
    b.addText(bn.u, { x: 1.5, y: 0.12, w: 2.3, h: 0.35, fontSize: 14, bold: true, ...ffTitle });
    b.addText(bn.d, { x: 1.5, y: 0.48, w: 2.3, h: 0.3, fontSize: 10, ...ffMuted });
  });

  // 右：步骤三段式说明
  const RX = CX + 4.3, RY = 1.3, RW = 4.4;
  s.addText("每一步 = 三段式", { x: RX, y: RY - 0.05, w: RW, h: 0.35, fontSize: 14, bold: true, ...ffTitle });

  const steps = [
    { n: "①", t: "输入 Input", d: "前序步骤的输出数据\n文本 / 表格 / 节点列表", c: C.indigo },
    { n: "②", t: "工具 Tool", d: "本步的核心算法\n分词 / 聚类 / 网络分析 / 情感打分", c: C.jade },
    { n: "③", t: "输出 Output", d: "算法中间状态\ntokens / 柱状图 / 散点 / 网络拓扑", c: C.amber },
  ];
  steps.forEach((st, i) => {
    const y = RY + 0.4 + i * 1.1;
    const b = s.addShape("roundRect", { x: RX, y, w: RW, h: 0.95, fill: { color: C.offwhite }, line: { color: st.c, width: 1.5 }, rectRadius: 0.1 });
    const d0 = b.addShape("ellipse", { x: 0.2, y: 0.18, w: 0.6, h: 0.6, fill: { color: st.c }, line: { color: st.c } });
    d0.addText(st.n, { x: 0, y: 0, w: 0.6, h: 0.6, fontSize: 18, color: C.light, bold: true, align: "center", valign: "middle" });
    b.addText(st.t, { x: 0.95, y: 0.12, w: RW - 1.15, h: 0.4, fontSize: 14, bold: true, ...ffTitle });
    b.addText(st.d, { x: 0.95, y: 0.5, w: RW - 1.15, h: 0.4, fontSize: 10, ...ffBody });
  });

  // 底部：播放器功能
  const playY = 4.6;
  s.addShape("roundRect", { x: CX, y: playY, w: CW, h: 0.55, fill: { color: C.indigo }, line: { color: C.indigo }, rectRadius: 0.1 });
  s.addText("● 点击单步推进   ● 自动播放   ● 步骤跳转   ● 上下步导航   ● 图表浏览器现场绘制",
    { x: CX, y: playY, w: CW, h: 0.55, fontSize: 11, color: C.light, align: "center", valign: "middle", fontFace: "Calibri" });

  s.render();
})();

// ---------- Slide 7: 14 种渲染器 ----------
(function slide7() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.rose }, line: { color: C.rose } });
  s.addText("步骤实验室 · 14 种可视化渲染器", { x: CX + 0.15, y: 0.25, w: 8, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("零依赖 SVG / HTML 纯前端绘制 · 覆盖人文计算全部常见图表类型", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  const renderers = [
    { n: "tokens", t: "词元着色", d: "分词高亮", c: C.jade },
    { n: "bars", t: "柱状图", d: "频次对比", c: C.jade },
    { n: "line", t: "折线图", d: "趋势演变", c: C.violet },
    { n: "scatter", t: "散点图", d: "聚类分布", c: C.violet },
    { n: "network", t: "网络图", d: "关系拓扑", c: C.amber },
    { n: "tree", t: "依存树", d: "句法结构", c: C.amber },
    { n: "matrix", t: "热力矩阵", d: "相似度", c: C.rose },
    { n: "geo", t: "地理图", d: "轨迹节点", c: C.rose },
    { n: "stat", t: "指标卡", d: "数值摘要", c: C.indigo },
    { n: "table", t: "数据表格", d: "明细展示", c: C.indigo },
    { n: "code", t: "代码块", d: "算法片段", c: C.jade },
    { n: "text", t: "文本", d: "语料片段", c: C.violet },
    { n: "mesh", t: "三维网格", d: "文物模型", c: C.amber },
    { n: "flow", t: "数据流", d: "编排链路", c: C.rose },
  ];
  const gridCols = 7, gridRows = 2;
  const cW = 1.2, cH = 1.5, gapX = 0.1, gapY = 0.15;
  const totalW = cW * gridCols + gapX * (gridCols - 1);
  const startX = (SLIDE_W - totalW) / 2;
  const gridY = 1.25;

  renderers.forEach((r, i) => {
    const col = i % gridCols, row = Math.floor(i / gridCols);
    const x = startX + col * (cW + gapX);
    const y = gridY + row * (cH + gapY);
    const b = s.addShape("roundRect", { x, y, w: cW, h: cH, fill: { color: C.offwhite }, line: { color: r.c, width: 1.5 }, rectRadius: 0.1 });
    const d0 = b.addShape("ellipse", { x: (cW - 0.5) / 2, y: 0.15, w: 0.5, h: 0.5, fill: { color: r.c }, line: { color: r.c } });
    d0.addText(String(i + 1), { x: 0, y: 0, w: 0.5, h: 0.5, fontSize: 12, color: C.light, bold: true, align: "center", valign: "middle" });
    b.addText(r.t, { x: 0, y: 0.7, w: cW, h: 0.4, fontSize: 12, bold: true, ...ffTitle, align: "center" });
    b.addText(r.d, { x: 0, y: 1.1, w: cW, h: 0.3, fontSize: 9, ...ffMuted, align: "center" });
    b.addText(r.n, { x: 0, y: 1.35, w: cW, h: 0.18, fontSize: 7, color: r.c, fontFace: "Consolas", align: "center" });
  });
  s.render();
})();

// ---------- Slide 8: 综合项目概览 ----------
(function slide8() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.jade }, line: { color: C.jade } });
  s.addText("05  综合项目 · 四大数据流", { x: CX + 0.15, y: 0.25, w: 8, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("把不同练习的算法串成完整的人文计算项目", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  const projects = [
    {
      t: "《红楼梦》数字人文全景档案", d: "6 步数据流",
      steps: "文本 → 网络 → 搭配 → 情感 → 图谱 → 展厅",
      tools: ["2A 分词", "2B 对话网", "3A 搭配", "4B 情感", "6A 图谱", "12A 展厅"],
      c: C.indigo,
    },
    {
      t: "一位唐代诗人的数字行旅", d: "6 步数据流",
      steps: "籍贯 → 轨迹 → 主题 → 情感 → 搭配 → 展厅",
      tools: ["5A 地图", "5B 轨迹", "4A 主题", "4B 情感", "3A 搭配", "12A 展厅"],
      c: C.violet,
    },
    {
      t: "从新闻到舆论：传媒事件全链条", d: "8 步数据流",
      steps: "采集 → 分类 → 实体 → 图谱 → 茧房 → 检测 → 展厅 → 报告",
      tools: ["8A 爬虫", "8B 分类", "10B NER", "6A 图谱", "11B 茧房", "14A 检测", "12A 展厅", "15B 报告"],
      c: C.amber,
    },
    {
      t: "文物数字生命史", d: "5 步数据流",
      steps: "扫描 → 转台 → 风格聚类 → 展厅 → 图录",
      tools: ["12B 扫描", "9B 转台", "9A 风格聚类", "12A 展厅", "15B 图录"],
      c: C.jade,
    },
  ];
  const pW = 4.2, pH = 1.85;
  projects.forEach((p, i) => {
    const r = Math.floor(i / 2), cc = i % 2;
    const x = CX + cc * (pW + 0.4), y = 1.3 + r * (pH + 0.35);
    const b = s.addShape("roundRect", { x, y, w: pW, h: pH, fill: { color: C.offwhite }, line: { color: p.c, width: 2 }, rectRadius: 0.15 });
    b.addShape("rect", { x: 0, y: 0, w: pW, h: 0.35, fill: { color: p.c }, line: { color: p.c } });
    b.addText(`综合项目 ${i + 1}`, { x: 0.15, y: 0, w: pW - 0.3, h: 0.35, fontSize: 10, color: C.light, bold: true, fontFace: "Calibri", valign: "middle" });
    b.addText(p.t, { x: 0.15, y: 0.42, w: pW - 0.3, h: 0.35, fontSize: 13, bold: true, ...ffTitle });
    b.addText(p.d, { x: pW - 1.2, y: 0.42, w: 1.05, h: 0.35, fontSize: 10, color: p.c, bold: true, align: "right", fontFace: "Calibri" });
    b.addText(p.steps, { x: 0.15, y: 0.82, w: pW - 0.3, h: 0.4, fontSize: 10, ...ffBody });
    // 工具标签
    b.addText("工具：", { x: 0.15, y: 1.22, w: 0.7, h: 0.32, fontSize: 9, color: p.c, bold: true, fontFace: "Calibri" });
    const tagText = p.tools.map((t, ti) => `#${t}`).join(" ");
    b.addText(tagText, { x: 0.8, y: 1.22, w: pW - 0.95, h: 0.55, fontSize: 8.5, ...ffMuted, fontFace: "Calibri" });
  });
  s.render();
})();

// ---------- Slide 9: 数据流详解 · 红楼梦 ----------
(function slide9() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.ink };
  // 标题色条
  s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.85, fill: { color: C.indigo }, line: { color: C.indigo } });
  s.addText("数据流详解：《红楼梦》数字人文全景档案", { x: CX, y: 0.12, w: 8, h: 0.55, fontSize: 20, bold: true, color: C.light, fontFace: "Microsoft YaHei" });
  s.addText("6 步串联 · 覆盖文本分析 → 社交网络 → 搭配词 → 情感曲线 → 知识图谱 → 数字展厅", { x: CX, y: 0.55, w: 8, h: 0.25, fontSize: 10, color: C.violet, fontFace: "Calibri" });

  // 6 步管道
  const steps = [
    { n: "01", t: "语料读取", d: "红楼梦文本", i: "文本文件", o: "段落列表", c: C.jade },
    { n: "02", t: "分词 + TF-IDF", d: "2A 文本挖掘", i: "段落", o: "词元 / 漂移", c: C.violet },
    { n: "03", t: "对话网络", d: "2B 红楼梦", i: "对话", o: "人物关系图", c: C.amber },
    { n: "04", t: "搭配词", d: "3A 搭配分析", i: "词对", o: "高频搭配表", c: C.rose },
    { n: "05", t: "情感 + 图谱", d: "4B + 6A", i: "回目文本", o: "情感曲线 + 网络图", c: C.jade },
    { n: "06", t: "数字展厅", d: "12A 虚拟展厅", i: "全部产出", o: "final_gallery.html", c: C.violet },
  ];
  const stepW = 1.35, stepH = 3.5;
  const totalSW = stepW * 6 + 0.1 * 5;
  const sX = (10 - totalSW) / 2;
  const sY = 1.15;

  steps.forEach((st, i) => {
    const x = sX + i * (stepW + 0.1);
    const b = s.addShape("roundRect", { x, y: sY, w: stepW, h: stepH, fill: { color: C.light }, line: { color: st.c, width: 2 }, rectRadius: 0.12 });
    b.addShape("rect", { x: 0, y: 0, w: stepW, h: 0.55, fill: { color: st.c }, line: { color: st.c } });
    b.addText(st.n, { x: 0, y: 0, w: stepW, h: 0.55, fontSize: 14, bold: true, color: C.light, align: "center", valign: "middle", fontFace: "Georgia" });
    b.addText(st.t, { x: 0.1, y: 0.62, w: stepW - 0.2, h: 0.4, fontSize: 12, bold: true, ...ffTitle, align: "center" });
    b.addText(st.d, { x: 0.1, y: 1.02, w: stepW - 0.2, h: 0.3, fontSize: 9, color: st.c, bold: true, align: "center", fontFace: "Calibri" });

    // 输入
    b.addShape("rect", { x: 0.1, y: 1.45, w: stepW - 0.2, h: 0.04, fill: { color: C.line }, line: { color: C.line } });
    b.addText("输入 Input", { x: 0.1, y: 1.52, w: stepW - 0.2, h: 0.25, fontSize: 8, color: C.muted, align: "center", fontFace: "Calibri" });
    b.addText(st.i, { x: 0.1, y: 1.77, w: stepW - 0.2, h: 0.3, fontSize: 9, ...ffBody, align: "center" });

    // 输出
    b.addShape("rect", { x: 0.1, y: 2.2, w: stepW - 0.2, h: 0.04, fill: { color: C.line }, line: { color: C.line } });
    b.addText("输出 Output", { x: 0.1, y: 2.27, w: stepW - 0.2, h: 0.25, fontSize: 8, color: C.muted, align: "center", fontFace: "Calibri" });
    b.addText(st.o, { x: 0.1, y: 2.52, w: stepW - 0.2, h: 0.7, fontSize: 9, ...ffBody, align: "center" });
  });

  // 箭头
  for (let i = 0; i < 5; i++) {
    const ax = sX + (i + 1) * stepW + i * 0.1 + 0.02;
    const ay = sY + stepH / 2 - 0.15;
    s.addShape("rightArrow", { x: ax, y: ay, w: 0.08, h: 0.3, fill: { color: C.amber }, line: { color: C.amber } });
  }

  // 底部说明
  s.addText("数据流编排器：importlib 动态载入各章练习模块，不含算法复制，纯函数链式调用。",
    { x: CX, y: 4.85, w: CW, h: 0.4, fontSize: 11, color: C.violet, align: "center", fontFace: "Calibri" });

  s.render();
})();

// ---------- Slide 10: 数据流详解 · 新闻舆情 ----------
(function slide10() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.amber }, line: { color: C.amber } });
  s.addText("新闻舆情全链条 · 8 步数据流", { x: CX + 0.15, y: 0.25, w: 8, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("完整覆盖采集 → 分类 → 实体 → 图谱 → 茧房 → AI 检测 → 展厅 → 报告", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  const steps = [
    { n: "1", t: "采集", d: "8A 爬虫", c: C.indigo },
    { n: "2", t: "分类", d: "8B 分类器", c: C.indigo },
    { n: "3", t: "实体", d: "10B NER", c: C.jade },
    { n: "4", t: "图谱", d: "6A 知识图谱", c: C.jade },
    { n: "5", t: "茧房", d: "11B 可视化", c: C.amber },
    { n: "6", t: "AI 检测", d: "14A 检测器", c: C.amber },
    { n: "7", t: "展厅", d: "12A 数字展", c: C.rose },
    { n: "8", t: "报告", d: "15B BibTeX", c: C.rose },
  ];

  const bY = 1.3, bH = 2.2;
  steps.forEach((st, i) => {
    const bW = 0.98;
    const x = CX + i * (bW + 0.05);
    const b = s.addShape("roundRect", { x, y: bY, w: bW, h: bH, fill: { color: st.c, transparency: 80 }, line: { color: st.c, width: 1.5 }, rectRadius: 0.1 });
    b.addShape("rect", { x: 0, y: 0, w: bW, h: 0.45, fill: { color: st.c }, line: { color: st.c } });
    b.addText(st.n, { x: 0, y: 0, w: bW, h: 0.45, fontSize: 16, bold: true, color: C.light, align: "center", valign: "middle", fontFace: "Georgia" });
    b.addText(st.t, { x: 0, y: 0.52, w: bW, h: 0.45, fontSize: 12, bold: true, ...ffTitle, align: "center" });
    b.addText(st.d, { x: 0, y: 0.97, w: bW, h: 0.35, fontSize: 9, color: st.c, bold: true, align: "center", fontFace: "Calibri" });
  });

  // 箭头
  for (let i = 0; i < 7; i++) {
    const ax = CX + (i + 1) * (0.98 + 0.05) - 0.05;
    s.addShape("rightArrow", { x: ax, y: bY + bH / 2 - 0.12, w: 0.12, h: 0.22, fill: { color: C.amber }, line: { color: C.amber } });
  }

  // 底部：输出
  s.addText("输出：classified_news.csv · entity_graph.html · final_gallery.html · report.md",
    { x: CX, y: bY + bH + 0.2, w: CW, h: 0.35, fontSize: 11, color: C.amber, align: "center", fontFace: "Calibri" });

  s.render();
})();

// ---------- Slide 11: 平台架构 ----------
(function slide11() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.indigo }, line: { color: C.indigo } });
  s.addText("06  平台架构", { x: CX + 0.15, y: 0.25, w: 7, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("离线单页应用 · 资源内联 · 清单自动生成", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  // 三层架构
  const layers = [
    {
      y: 1.3, h: 1.0, c: C.indigo, t: "第 1 层：数据层",
      items: [
        { n: "章节练习", d: "14 章 / 27 练习 / 独立目录" },
        { n: "综合项目", d: "4 个 meta-*/ / pipeline_log.json" },
        { n: "build_manifest", d: "扫描 output/ → manifest.js" },
      ],
    },
    {
      y: 2.45, h: 1.2, c: C.jade, t: "第 2 层：步骤引擎",
      items: [
        { n: "steps.js", d: "2–7 章步骤定义" },
        { n: "steps-extra.js", d: "8–15 章步骤定义" },
        { n: "lab.js", d: "14 种 SVG/HTML 渲染器 + 步骤播放器" },
      ],
    },
    {
      y: 3.8, h: 1.35, c: C.violet, t: "第 3 层：交互层（纯前端）",
      items: [
        { n: "index.html", d: "零依赖页面框架" },
        { n: "styles.css", d: "离线主题 · 明暗切换" },
        { n: "app.js", d: "路由 / 状态 / 进度 / 弹层" },
      ],
    },
  ];

  layers.forEach((lay) => {
    const b = s.addShape("roundRect", { x: CX, y: lay.y, w: CW, h: lay.h, fill: { color: lay.c, transparency: 88 }, line: { color: lay.c, width: 1.5 }, rectRadius: 0.12 });
    b.addShape("rect", { x: 0, y: 0, w: 0.08, h: lay.h, fill: { color: lay.c }, line: { color: lay.c } });
    b.addText(lay.t, { x: 0.2, y: 0.08, w: 4, h: 0.35, fontSize: 13, bold: true, color: lay.c, fontFace: "Microsoft YaHei" });
    lay.items.forEach((it, i) => {
      const iy = 0.45 + i * 0.3;
      b.addShape("ellipse", { x: 0.25, y: iy + 0.05, w: 0.12, h: 0.12, fill: { color: lay.c }, line: { color: lay.c } });
      b.addText(`${it.n} — ${it.d}`, { x: 0.5, y: iy, w: CW - 0.7, h: 0.3, fontSize: 10, ...ffBody });
    });
  });

  // 数据流箭头
  for (let i = 0; i < 2; i++) {
    const ay = 1.3 + 1.0 + i * 1.2 + 0.05;
    s.addShape("downArrow", { x: MX - 0.1, y: ay, w: 0.2, h: 0.25, fill: { color: C.amber }, line: { color: C.amber } });
  }

  s.render();
})();

// ---------- Slide 12: 技术特色 ----------
(function slide12() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.rose }, line: { color: C.rose } });
  s.addText("技术特色 · 六大亮点", { x: CX + 0.15, y: 0.25, w: 7, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("教学友好设计 · 零第三方依赖 · 纯标准库实现", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  const feats = [
    { n: "1", t: "离线化", d: "所有 HTML 内联 SVG/JS/数据，不请求 CDN 或瓦片", c: C.jade },
    { n: "2", t: "纯标准库", d: "viz.py 提供纯 Python SVG 图表 + KMeans，无需 matplotlib/gensim", c: C.violet },
    { n: "3", t: "资源内联清单", d: "build_manifest.py 扫描 output/ 自动生成 manifest.js", c: C.amber },
    { n: "4", t: "双轨脚本", d: "*_lite.py（零依赖默认）+ 原版脚本（完整对比）", c: C.rose },
    { n: "5", t: "可复现", d: "每项练习 = README + 脚本 + 样例数据 + 产出物 + 报告", c: C.indigo },
    { n: "6", t: "可扩展", d: "新增综合项目只需目录 + run_pipeline.py + 一行登记", c: C.jade },
  ];
  const fW = (CW - 0.5) / 3, fH = 1.1;
  feats.forEach((f, i) => {
    const r = Math.floor(i / 3), cc = i % 3;
    const x = CX + cc * (fW + 0.25), y = 1.3 + r * (fH + 0.2);
    const b = s.addShape("roundRect", { x, y, w: fW, h: fH, fill: { color: C.offwhite }, line: { color: f.c, width: 1.5 }, rectRadius: 0.12 });
    const d0 = b.addShape("ellipse", { x: 0.18, y: 0.12, w: 0.45, h: 0.45, fill: { color: f.c }, line: { color: f.c } });
    d0.addText(f.n, { x: 0, y: 0, w: 0.45, h: 0.45, fontSize: 14, color: C.light, bold: true, align: "center", valign: "middle", fontFace: "Georgia" });
    b.addText(f.t, { x: 0.75, y: 0.1, w: fW - 0.95, h: 0.4, fontSize: 14, bold: true, ...ffTitle });
    b.addText(f.d, { x: 0.15, y: 0.6, w: fW - 0.3, h: 0.4, fontSize: 10, ...ffBody });
  });
  s.render();
})();

// ---------- Slide 13: 产出物展示 ----------
(function slide13() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.violet }, line: { color: C.violet } });
  s.addText("产出物示例 · 真实运行结果", { x: CX + 0.15, y: 0.25, w: 8, h: 0.55, fontSize: 24, ...ffTitle });
  s.addText("221 个产出物 · 覆盖多模态 · 可直接用于课堂展示与互评", { x: CX + 0.15, y: 0.75, w: 8, h: 0.35, fontSize: 12, ...ffMuted });

  // 图片网格（2×2）
  const imgs = [
    { f: "dialog_network.png", t: "红楼梦对话网络", d: "ch02 · 2B" },
    { f: "daily_count.png", t: "新闻每日舆情", d: "ch08 · 8B" },
    { f: "cluster_scatter.png", t: "绘画风格聚类", d: "ch09 · 9A" },
    { f: "music_network.png", t: "音乐合作网络", d: "ch07 · 7B" },
  ];
  const imgW = 4.3, imgH = 1.9;
  imgs.forEach((im, i) => {
    const r = Math.floor(i / 2), cc = i % 2;
    const x = CX + cc * (imgW + 0.3), y = 1.25 + r * (imgH + 0.35);
    const b = s.addShape("roundRect", { x, y, w: imgW, h: imgH, fill: { color: C.offwhite }, line: { color: C.line, width: 1 }, rectRadius: 0.1 });
    const p = path.join(ASSETS, im.f);
    b.addImage({ path: p, x: 0.1, y: 0.1, w: imgW - 0.2, h: imgH - 0.45 });
    b.addText(im.t, { x: 0.1, y: imgH - 0.32, w: imgW - 0.2, h: 0.25, fontSize: 11, bold: true, ...ffTitle });
    b.addText(im.d, { x: imgW - 1.1, y: imgH - 0.32, w: 1.0, h: 0.25, fontSize: 9, color: C.muted, fontFace: "Calibri", align: "right" });
  });
  s.render();
})();

// ---------- Slide 14: 运行与使用 ----------
(function slide14() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.jade }, line: { color: C.jade } });
  s.addText("运行方式 · 三步上手", { x: CX + 0.15, y: 0.25, w: 7, h: 0.55, fontSize: 24, ...ffTitle });

  const steps = [
    { n: "01", t: "准备环境", d: "Python 3.10+\n零依赖脚本默认可直接运行\n原生依赖脚本需 pip install", c: C.indigo },
    { n: "02", t: "运行练习", d: "cd ch0X-xxx && python *_lite.py\n产出物自动输出到 output/\nREADME 说明数据来源与授权", c: C.jade },
    { n: "03", t: "打开平台", d: "双击 platform/index.html\n步骤实验室 / 综合项目 / 练习库\n浏览器内 81 步可视化交互", c: C.violet },
  ];
  const stW = (CW - 0.4) / 3, stH = 3.0;
  steps.forEach((st, i) => {
    const x = CX + i * (stW + 0.2), y = 1.2;
    const b = s.addShape("roundRect", { x, y, w: stW, h: stH, fill: { color: C.offwhite }, line: { color: st.c, width: 2 }, rectRadius: 0.15 });
    b.addShape("rect", { x: 0, y: 0, w: stW, h: 0.8, fill: { color: st.c }, line: { color: st.c } });
    b.addText(st.n, { x: 0, y: 0, w: stW, h: 0.8, fontSize: 28, bold: true, color: C.light, align: "center", valign: "middle", fontFace: "Georgia" });
    b.addText(st.t, { x: 0.2, y: 0.9, w: stW - 0.4, h: 0.4, fontSize: 16, bold: true, ...ffTitle });
    b.addText(st.d, { x: 0.2, y: 1.35, w: stW - 0.4, h: 1.55, fontSize: 11, ...ffBody });
    // 中间箭头
    if (i < 2) {
      const ax = x + stW + 0.02;
      s.addShape("rightArrow", { x: ax, y: y + stH / 2 - 0.15, w: 0.16, h: 0.3, fill: { color: C.amber }, line: { color: C.amber } });
    }
  });

  // 评分体系
  s.addText("评分量表：common/rubric.md · 五维评价（脚本完整性 / 数据处理 / 分析深度 / 产出物质量 / 文档规范）",
    { x: CX, y: 4.45, w: CW, h: 0.35, fontSize: 11, ...ffMuted });

  s.render();
})();

// ---------- Slide 15: 使用场景 ----------
(function slide15() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.paper };
  s.addShape("rect", { x: 0, y: 0, w: 0.1, h: SLIDE_H, fill: { color: C.amber }, line: { color: C.amber } });
  s.addText("推荐使用场景", { x: CX + 0.15, y: 0.25, w: 7, h: 0.55, fontSize: 24, ...ffTitle });

  const scenes = [
    { n: "◆", t: "课堂演示", d: "步骤实验室的交互式可视化\让抽象算法看得见 · 降低理解门槛", c: C.jade },
    { n: "▲", t: "个人学习", d: "按章节顺序自练\每章 30 分钟出结果\产出物即学习成果", c: C.violet },
    { n: "●", t: "小组作业", d: "选一个综合项目\分工做各步骤\汇集成完整数据流 + 数字展厅 + 研究报告", c: C.amber },
    { n: "■", t: "课程考核", d: "评分量表五维评价\脚本 + 产出物 + 报告 + 步骤说明\可量化可互评", c: C.rose },
  ];
  scenes.forEach((sc, i) => {
    const x = CX, y = 1.2 + i * 0.9;
    const b = s.addShape("roundRect", { x, y, w: CW, h: 0.78, fill: { color: C.offwhite }, line: { color: sc.c, width: 1.5 }, rectRadius: 0.1 });
    const d0 = b.addShape("ellipse", { x: 0.2, y: 0.12, w: 0.55, h: 0.55, fill: { color: sc.c }, line: { color: sc.c } });
    d0.addText(sc.n, { x: 0, y: 0, w: 0.55, h: 0.55, fontSize: 16, color: C.light, bold: true, align: "center", valign: "middle" });
    b.addText(sc.t, { x: 0.9, y: 0.15, w: 1.8, h: 0.5, fontSize: 15, bold: true, ...ffTitle, valign: "middle" });
    b.addText(sc.d, { x: 2.7, y: 0.12, w: CW - 2.9, h: 0.55, fontSize: 11, ...ffBody });
  });
  s.render();
})();

// ---------- Slide 16: Thank You ----------
(function slide16() {
  const s = wrapSlide(pres.addSlide(), pres);
  s.background = { color: C.ink };
  s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.12, fill: { color: C.jade }, line: { color: C.jade } });
  s.addShape("rect", { x: 0, y: 5.5, w: 10, h: 0.12, fill: { color: C.amber }, line: { color: C.amber } });

  s.addText("Thank You", { x: 0, y: 1.4, w: 10, h: 1.2, fontSize: 48, bold: true, color: C.jade, fontFace: "Georgia", align: "center", charSpacing: 3 });
  s.addText("《数字人文教程》步步练", { x: 0, y: 2.6, w: 10, h: 0.7, fontSize: 24, bold: true, color: C.light, fontFace: "Microsoft YaHei", align: "center" });
  s.addText("—— 教材第 2-15 章配套可交互练习项目 ——", { x: 0, y: 3.3, w: 10, h: 0.4, fontSize: 14, color: C.violet, fontFace: "Microsoft YaHei", align: "center" });

  s.addShape("roundRect", { x: 3.5, y: 4.0, w: 3.0, h: 0.8, fill: { color: C.indigo }, line: { color: C.indigo }, rectRadius: 0.2 });
  s.addText("双击 platform/index.html 开始体验", { x: 3.5, y: 4.0, w: 3.0, h: 0.8, fontSize: 11, color: C.light, fontFace: "Calibri", align: "center", valign: "middle" });

  s.render();
})();

// ============================================================
// 输出
// ============================================================
const out = path.join(__dirname, "数字人文步步练_介绍.pptx");
pres.writeFile({ fileName: out }).then(() => {
  console.log("✓ PPT generated:", out);
  console.log("  Slides:", pres.slides.length);
}).catch(e => { console.error("PPT generation failed:", e); process.exit(1); });
