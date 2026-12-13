/* 步骤实验室数据 · 由 platform/steps.js 手工维护
 * 每个练习 = 若干可点击推进的步骤；每步 = 输入 -> 工具 -> 输出。
 * 核心算法在浏览器内用 JS 重算，view 描述如何渲染中间状态。
 *
 * view.type: tokens | table | bars | line | scatter | network | tree | text | matrix | stat | geo | mesh | flow | code
 */
(function () {
  "use strict";
  const S = {};

  // ============ 第 2 章 文本挖掘 ============
  S["2-A"] = {
    title: "词频 → TF-IDF → 特征漂移", tool: "标准库分词 + TF-IDF",
    steps: [
      {
        title: "① 读入语料并切分词语",
        desc: "把两段《红楼梦》模拟语料读进来，按二元切分产生词项。点“执行”看看文本如何变成词序列。",
        tool: "分词器", input: { type: "text", text: "宝玉笑道：这个妹妹我曾见过的。黛玉心中想着，这人好生奇怪，倒像在那里见过一般。" },
        output: { type: "tokens", tokens: ["宝玉", "笑道", "这个", "妹妹", "我曾", "见过", "的", "黛玉", "心中", "想着", "这人", "好生", "奇怪", "倒像", "那里", "见过", "一般"] },
        code: "tokens = [ corpus[i:i+2] for i in range(len(corpus)-1) ]"
      },
      {
        title: "② 统计词频，取前 10",
        desc: "对全语料计数。前几位都是“说道/院里/只见”——这些是叙述套语，未必有区分度。",
        tool: "Counter", input: { type: "text", text: "统计 80 回模拟语料中每个二元词项的出现次数…" },
        output: { type: "bars", items: [["说道", 576], ["院里", 576], ["只见", 576], ["府中", 576], ["这一日", 480], ["众人", 480], ["宝玉", 462], ["黛玉", 430], ["笑道", 388], ["那里", 360]] },
        code: "Counter(tokens).most_common(10)"
      },
      {
        title: "③ 前后 40 回的 TF-IDF 漂移",
        desc: "把前 40 回与后 40 回当两篇文档，算 TF-IDF 差值。正值偏向早期，负值偏向后世。",
        tool: "TF-IDF", input: { type: "text", text: "D1 = 前 40 回；D2 = 后 40 回；计算 tf × idf 并相减" },
        output: { type: "bars", items: [["花园/诗词（早期）", 0.62], ["宴饮（早期）", 0.48], ["仕途（后期）", -0.71], ["抄检（后期）", -0.55], ["病因（后期）", -0.44]], signed: true },
        code: "tfidf = tf * log(N / df)"
      }
    ]
  };

  S["2-B"] = {
    title: "对话网络与中心人物", tool: "共现网络 + 度数中心性",
    steps: [
      {
        title: "① 从对话抽取人物共现",
        desc: "一句“宝玉道…黛玉听了…”里两人同时出现，就连一条边。",
        tool: "共现抽取", input: { type: "text", text: "宝玉道：“这个妹妹我曾见过的。”黛玉听了，微微一笑。" },
        output: { type: "tokens", tokens: ["宝玉", "—", "黛玉", "（同句共现 → 连边）"] },
        code: "for sent in sentences: link(all names in sent)"
      },
      {
        title: "② 建网并累计加权度数",
        desc: "边权重 = 共现次数。把一个人所有边的权重加起来，得到加权度数。",
        tool: "networkx", input: { type: "text", text: "人物共现对 → 无向加权图 G" },
        output: { type: "network", nodes: [["贾宝玉", 375], ["林黛玉", 298], ["贾母", 235], ["王熙凤", 175], ["薛宝钗", 140], ["袭人", 65]], edges: [["贾宝玉", "林黛玉", 9], ["贾宝玉", "袭人", 7], ["贾宝玉", "薛宝钗", 6], ["贾母", "王熙凤", 5], ["贾宝玉", "贾母", 5], ["林黛玉", "薛宝钗", 4]] },
        code: "degree[v] = sum(w for _,v,w in G.edges(v, data='weight'))"
      },
      {
        title: "③ 按度数排序，找中心人物",
        desc: "贾宝玉 375 高居第一，是网络的枢纽；这印证了它在叙事结构里的中心位置。",
        tool: "排序", input: { type: "text", text: "各节点加权度数…" },
        output: { type: "bars", items: [["贾宝玉", 375], ["林黛玉", 298], ["贾母", 235], ["王熙凤", 175], ["薛宝钗", 140], ["袭人", 65]] },
        code: "sorted(degree.items(), key=lambda x: -x[1])"
      }
    ]
  };

  // ============ 第 3 章 语料库 ============
  S["3-A"] = {
    title: "搭配词与互信息", tool: "窗口共现 + MI",
    steps: [
      {
        title: "① 滑动窗口取共现词",
        desc: "以“雨”为节点词，左右各取 5 个词，统计谁常和它一起出现。",
        tool: "窗口扫描", input: { type: "text", text: "秋夜 雨 落在 青石板 路上 发出 细碎 声响" },
        output: { type: "tokens", tokens: ["[秋夜]", "雨", "落在→", "青石板→", "路上→", "发出→", "细碎→"] },
        code: "window(text, keyword='雨', span=5)"
      },
      {
        title: "② 共现频次与平均距离",
        desc: "“落在”共现 4 次、平均距离 2.25；“看”2 次但距离更近。距离越近，搭配越紧。",
        tool: "Counter", input: { type: "text", text: "统计每个搭配词的次数与位置距离…" },
        output: { type: "table", cols: ["搭配词", "次数", "平均距离", "MI"], rows: [["落在", "4", "2.25", "5.4708"], ["声音", "3", "3.0", "5.4708"], ["看", "2", "1.5", "5.4708"], ["城市", "2", "3.0", "5.4708"]] },
        code: "MI = log2( N*c / (n_word * n_collocate) )"
      },
      {
        title: "③ 互信息并列，不可排序",
        desc: "小语料里 MI 全是 5.4708——因为每个词都只出现一次节点词。这里要看清：并列值不能强行排名。",
        tool: "判读", input: { type: "text", text: "MI 值全部相等" },
        output: { type: "stat", stats: [["MI 取值", "5.4708"], ["并列词数", "6 个"], ["可排序性", "不可排序"]] },
        code: "# 语料过小 → MI 失去区分度"
      }
    ]
  };

  S["3-B"] = {
    title: "依存句法树", tool: "规则近似依存分析",
    steps: [
      {
        title: "① 输入句子并分词",
        desc: "取一句“曲曲折折的荷塘上面弥望着田田的叶子”。先看切分结果。",
        tool: "分词", input: { type: "text", text: "曲曲折折 的 荷塘 上面 弥望着 田田 的 叶子" },
        output: { type: "tokens", tokens: ["曲曲折折", "的", "荷塘", "上面", "弥望着", "田田", "的", "叶子"] },
        code: "tokens = sentence.split()"
      },
      {
        title: "② 判定中心词与依附关系",
        desc: "规则法把动词当根，名词按前后位置定主宾/定中，虚词挂在相邻实词上。",
        tool: "规则", input: { type: "text", text: "动词 → ROOT；名词 → nsubj/obj/nmod；的 → mark" },
        output: { type: "tree", tokens: ["曲曲折折", "的", "荷塘", "上面", "弥望着", "田田", "的", "叶子"], edges: [[4, 2, "nsubj"], [2, 0, "amod"], [2, 1, "mark"], [4, 5, "obj"], [5, 6, "mark"], [7, 4, "obl"]] },
        code: "head = nearest verb / noun by position"
      },
      {
        title: "③ 渲染依存树",
        desc: "弧线连接中心词与依存词，标签写在弧上。与 spaCy 的模型输出相比，规则法更快但覆盖面窄。",
        tool: "SVG 绘制", input: { type: "text", text: "依存边集 → 弧线坐标" },
        output: { type: "tree", tokens: ["曲曲折折", "的", "荷塘", "上面", "弥望着", "田田", "的", "叶子"], edges: [[4, 2, "nsubj"], [2, 0, "amod"], [4, 5, "obj"], [5, 6, "mark"]] },
        code: "render_arcs(head, dep, label)"
      }
    ]
  };

  // ============ 第 4 章 文学 ============
  S["4-A"] = {
    title: "主题聚类（TF-IDF + KMeans）", tool: "TF-IDF + KMeans",
    steps: [
      {
        title: "① 文本向量化",
        desc: "31 首诗切成词，去停用词后统计 TF-IDF，每首诗变成一个高维向量。",
        tool: "TF-IDF", input: { type: "text", text: "北岛/舒婷/顾城 共 31 首诗 → 词袋 → 向量" },
        output: { type: "matrix", cols: ["孤独", "自由", "黑夜", "阳光", "泥土"], rows: [["诗01", [3, 0, 2, 0, 0]], ["诗02", [0, 2, 0, 3, 0]], ["诗03", [1, 0, 3, 0, 1]]] },
        code: "tfidf = tf * log(N / df)"
      },
      {
        title: "② KMeans 迭代归簇",
        desc: "选 5 个初始中心，反复“归到最近中心 → 重算中心”。这里能看清每轮簇心怎么移动。",
        tool: "KMeans", input: { type: "scatter", points: [[2, 7], [3, 6], [8, 2], [7, 3], [5, 8]], centers: [[2, 7], [8, 2]], iter: 0 },
        output: { type: "scatter", points: [[2, 7, 0], [3, 6, 0], [8, 2, 1], [7, 3, 1], [5, 8, 0]], centers: [[3, 7], [7, 3]], iter: 3 },
        code: "for _ in range(20): assign → update"
      },
      {
        title: "③ 提取各簇主题词",
        desc: "每簇取 TF-IDF 最高的词。簇1偏“孤独/自由/黑暗”，簇2偏“梦见/阳光/温暖”。",
        tool: "主题词", input: { type: "text", text: "5 个簇，每簇按质心词权重排序…" },
        output: { type: "table", cols: ["簇", "主题词（Top 5）"], rows: [["簇1", "孤独 / 自由 / 渴望 / 黑暗 / 自己"], ["簇2", "梦见 / 阳光 / 呼吸 / 抬头 / 世界"], ["簇3", "永恒 / 看见 / 相信 / 古老 / 记忆"], ["簇4", "透明 / 感受 / 泥土 / 眼睛 / 天空"]] },
        code: "top_weights(centroid, k=5)"
      }
    ]
  };

  S["4-B"] = {
    title: "逐章情感曲线", tool: "情感词典 + 计分",
    steps: [
      {
        title: "① 逐章扫描情感词",
        desc: "对每章数正词与负词。第四章“热闹×1、笑×1、爱×2、亮×2”对“死×1”。",
        tool: "词典", input: { type: "text", text: "第四章 白孝文：热闹 笑 爱 爱 亮 亮 / 死" },
        output: { type: "tokens", tokens: ["热闹+", "笑+", "爱+", "爱+", "亮+", "亮+", "死−"] },
        code: "hits = [w for w in tokens if w in lexicon]"
      },
      {
        title: "② 计算情感分",
        desc: "score = 正词数 /（正+负）。第四章 8:1 → 0.8889，是全book最高点。",
        tool: "计分", input: { type: "text", text: "score = pos / (pos + neg)" },
        output: { type: "stat", stats: [["正词命中", "8"], ["负词命中", "1"], ["情感分", "0.8889"]] },
        code: "score = pos / (pos + neg)"
      },
      {
        title: "③ 连成曲线看起伏",
        desc: "10 章的点连成线：第四章冲高、第六章“风”跌到 0.2857。曲线让情绪起伏一眼可见。",
        tool: "折线", input: { type: "text", text: "10 章分数序列 → 折线图" },
        output: { type: "line", points: [[1, 0.5], [2, 0.4667], [3, 0.375], [4, 0.8889], [5, 0.8], [6, 0.2857], [7, 0.55], [8, 0.5], [9, 0.4], [10, 0.35]], labels: ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"] },
        code: "plot(chapters, scores)"
      }
    ]
  };

  // ============ 第 5 章 地理 ============
  S["5-A"] = {
    title: "地名 → 坐标 → 地图", tool: "地理编码 + GeoJSON",
    steps: [
      {
        title: "① 收集诗人出生地",
        desc: "从史料取出 5 位唐代诗人的出生地名称。",
        tool: "数据表", input: { type: "table", cols: ["诗人", "出生地"], rows: [["李白", "碎叶城"], ["杜甫", "河南巩县"], ["白居易", "河南新郑"], ["王维", "山西蒲州"], ["李商隐", "河南荥阳"]] },
        output: { type: "text", text: "地名是字符串，机器无法直接画在地图上——需要坐标。" }
      },
      {
        title: "②  geocoding 转成经纬度",
        desc: "查表得到 lon/lat。李白出生地碎叶城的现代对应存在争议，样例修正为“吉尔吉斯斯坦托克马克附近”（原值“托卡耶夫”为误写，已核对修正）。",
        tool: "Nominatim/内置表", input: { type: "text", text: "碎叶城 / 河南巩县 / 河南新郑 …" },
        output: { type: "table", cols: ["诗人", "lon", "lat"], rows: [["李白", "73.1", "44.51"], ["杜甫", "113.01", "34.82"], ["白居易", "113.72", "34.4"], ["王维", "110.87", "34.9"], ["李商隐", "113.51", "34.8"]] },
        code: "geocode(place) → (lon, lat)"
      },
      {
        title: "③ 投影成点图",
        desc: "把经纬度映射到 SVG 坐标，得到出生地分布。多点集中在河南，形成中原 cluster。",
        tool: "SVG 投影", input: { type: "text", text: "(lon, lat) → (x, y)" },
        output: { type: "geo", points: [["李白", 73.1, 44.51], ["杜甫", 113.01, 34.82], ["白居易", 113.72, 34.4], ["王维", 110.87, 34.9], ["李商隐", 113.51, 34.8]] },
        code: "x = (lon - lon_min) / span * W"
      }
    ]
  };

  S["5-B"] = {
    title: "游历轨迹地图", tool: "内联 SVG + 原生 JS",
    steps: [
      {
        title: "① 事件节点数据",
        desc: "10 个“城市—年份—事件”节点，是轨迹的锚点。",
        tool: "JSON", input: { type: "text", text: "trajectories.json：10 节点 / 6 路线" },
        output: { type: "table", cols: ["城市", "年份", "事件"], rows: [["洛阳", "744", "初入长安"], ["长安", "746", "供奉翰林"], ["洛阳", "755", "与杜甫相会"], ["成都", "760", "草堂落成"]] }
      },
      {
        title: "② 连接成路线",
        desc: "按时间顺序把节点连成折线，形成游历路径。",
        tool: "路径", input: { type: "text", text: "按 year 排序 → 连线" },
        output: { type: "geo", points: [["洛阳", 112.45, 34.62], ["长安", 108.94, 34.34], ["洛阳", 112.45, 34.62], ["成都", 104.07, 30.67]], routes: [[[112.45, 34.62], [108.94, 34.34], [112.45, 34.62], [104.07, 30.67]]] },
        code: "path = sorted(nodes, key=year)"
      },
      {
        title: "③ 点击筛选交互",
        desc: "在页面里点城市名，只显示相关路线——这是静态图做不到的。",
        tool: "JS 事件", input: { type: "text", text: "click → filter(route by city)" },
        output: { type: "flow", nodes: ["点击城市", "过滤路线", "高亮显示"], active: 2 },
        code: "btn.onclick = () => render(filtered)"
      }
    ]
  };

  // ============ 第 6 章 哲学 ============
  S["6-A"] = {
    title: "哲学概念知识图谱", tool: "力导向布局",
    steps: [
      {
        title: "① 节点与三类边",
        desc: "30 节点、50 边，边分 influenced / opposed / inherited 三类。",
        tool: "JSON", input: { type: "text", text: "nodes: 10 哲学家 + 20 概念；edges: 影响/反对/继承" },
        output: { type: "table", cols: ["边类型", "含义", "示例"], rows: [["influenced", "影响", "黑格尔 → 马克思"], ["opposed", "反对", "萨特 ↔ 加缪"], ["inherited", "继承", "胡塞尔 → 海德格尔"]] }
      },
      {
        title: "② 力导向迭代布局",
        desc: "斥力把节点推开、弹簧把相连节点拉近，迭代若干轮后趋于稳定。",
        tool: "力导向", input: { type: "text", text: "随机坐标 → 斥力 + 引力迭代" },
        output: { type: "network", nodes: [["黑格尔", 8], ["马克思", 6], ["萨特", 7], ["加缪", 6], ["海德格尔", 8], ["胡塞尔", 6], ["存在", 5], ["自由", 5], ["异化", 5], ["荒诞", 4]], edges: [["黑格尔", "马克思", 2], ["萨特", "加缪", 1], ["胡塞尔", "海德格尔", 2], ["萨特", "存在", 1], ["加缪", "荒诞", 1], ["马克思", "异化", 1]] },
        code: "for _ in range(300): repel() + attract()"
      },
      {
        title: "③ 度中心性与对偶张力",
        desc: "黑格尔度数最高。有 3 对节点同时连“影响”和“反对”边——这就是对偶张力。",
        tool: "图分析", input: { type: "text", text: "统计度数 + 查同点多类型边" },
        output: { type: "stat", stats: [["节点数", "30"], ["边数", "50"], ["同点多类型边", "7 组"], ["影响+反对", "3 组"]] },
        code: "Counter(degree) / find multi-type pairs"
      }
    ]
  };

  // ============ 第 7 章 音乐 ============
  S["7-A"] = {
    title: "音频频谱与风格聚类", tool: "Goertzel 频谱 + KMeans",
    steps: [
      {
        title: "① 合成信号",
        desc: "没有真实音频时，用不同频率的正弦叠加合成 5 类风格的样本。",
        tool: "信号生成", input: { type: "text", text: "genre = jazz/rock/classical/electronic/folk；叠加 3~5 个频率" },
        output: { type: "line", points: [[0, 0.8], [1, 0.2], [2, 0.6], [3, 0.1], [4, 0.75], [5, 0.3], [6, 0.9], [7, 0.15]], labels: ["0", "1", "2", "3", "4", "5", "6", "7"] },
        code: "signal[i] = Σ A_k sin(2π f_k i / N)"
      },
      {
        title: "② Goertzel 提频谱",
        desc: "对每个目标频率算能量，得到 10 维特征。古典能量集中在低频，电子高频占比高。",
        tool: "Goertzel", input: { type: "text", text: "时域信号 → 频域能量" },
        output: { type: "bars", items: [["jazz·低频", 0.51], ["jazz·高频", 0.06], ["rock·低频", 0.57], ["electronic·高频", 0.62], ["classical·低频", 0.71]] },
        code: "power = |Σ x[n] e^(-j2πkn/N)|²"
      },
      {
        title: "③ KMeans 分类与混淆",
        desc: "5 类各 20 样本，聚类准确率 65%——合成参数太接近，风格边界模糊。",
        tool: "KMeans", input: { type: "text", text: "10 维特征 → k=5 聚类 → 对照真实标签" },
        output: { type: "matrix", cols: ["jazz", "rock", "classical", "electronic", "folk"], rows: [["jazz", [11, 4, 2, 1, 2]], ["rock", [3, 12, 1, 3, 1]], ["classical", [2, 1, 13, 0, 4]], ["electronic", [1, 2, 0, 14, 3]], ["folk", [2, 2, 3, 1, 12]]] },
        code: "accuracy = 65% (synthetic samples)"
      }
    ]
  };

  S["7-B"] = {
    title: "音乐合作网络", tool: "PageRank",
    steps: [
      {
        title: "① 合作记录建图",
        desc: "两位乐手同录一张专辑就连边，权重是合作次数。",
        tool: "建图", input: { type: "text", text: "collaborations.csv：source / target / weight" },
        output: { type: "network", nodes: [["John Coltrane", 3], ["Miles Davis", 3], ["Herbie Hancock", 3], ["Thelonious Monk", 3], ["Charlie Parker", 2]], edges: [["Miles Davis", "John Coltrane", 4], ["Miles Davis", "Herbie Hancock", 3], ["John Coltrane", "Thelonious Monk", 2], ["Charlie Parker", "John Coltrane", 2]] }
      },
      {
        title: "② PageRank 迭代",
        desc: "PR(v) = (1-d)/N + d × Σ PR(u)/出度(u)。迭代到收敛，度数相近时看谁连向更重要的人。",
        tool: "PageRank", input: { type: "text", text: "d=0.85，迭代 100 轮至收敛" },
        output: { type: "table", cols: ["排名", "音乐人", "PageRank"], rows: [["1", "John Coltrane", "0.0853"], ["2", "Miles Davis", "0.0833"], ["3", "Herbie Hancock", "0.0792"], ["4", "Thelonious Monk", "0.0740"], ["5", "Charlie Parker", "0.0664"]] },
        code: "pr[v] = (1-d)/N + d * Σ pr[u]/outdeg(u)"
      },
      {
        title: "③ 交叉验证",
        desc: "纯 Python 迭代的五个数值与原 networkx 版 CSV 逐位一致——这是两种实现互相印证。",
        tool: "校验", input: { type: "text", text: "对比 pagerank_top.csv 与 lite 版输出" },
        output: { type: "stat", stats: [["对比项", "5 个数值"], ["逐位一致", "是"], ["结论", "交叉验证通过"]] },
        code: "assert all(abs(a-b) < 1e-9)"
      }
    ]
  };

  // 后续章节在 steps-extra.js 中继续定义
  window.DH_STEPS_PART1 = S;
})();
