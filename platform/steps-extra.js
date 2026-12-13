/* 步骤实验室数据（续）· 第 8–15 章 */
(function () {
  "use strict";
  const S = {};

  // ============ 第 8 章 新闻 ============
  S["8-A"] = {
    title: "新闻爬虫", tool: "RSS 解析 + 日期过滤",
    steps: [
      {
        title: "① 请求 RSS 源",
        desc: "向新闻站点的 RSS 地址发出请求，拿回 XML。无网络时用本地样例兜底。",
        tool: "urllib", input: { type: "text", text: "GET https://news.example.com/rss → XML 文本" },
        output: { type: "code", lines: ["<rss><channel><item>", "  <title>沪上青年艺术家作品展</title>", "  <pubDate>2026-12-05</pubDate>", "</item></channel></rss>"] },
        code: "resp = urlopen(url); xml = resp.read()"
      },
      {
        title: "② 解析条目",
        desc: "用 ElementTree 抽出标题、链接、发布时间三个字段。",
        tool: "ElementTree", input: { type: "code", lines: ["<item>…</item> × 30"] },
        output: { type: "table", cols: ["日期", "标题", "来源"], rows: [["2026-12-05", "沪上青年艺术家作品展", "文化"], ["2026-12-05", "半导体产业链论坛在沪举行", "科技"], ["2026-12-04", "城市马拉松报名启动", "体育"]] },
        code: "for item in root.findall('.//item')"
      },
      {
        title: "③ 按日期统计",
        desc: "过滤最近 7 天，按天计数画柱状图。样例共 30 条、覆盖 6 天。",
        tool: "Counter", input: { type: "text", text: "30 条新闻，按 pub_date 归组…" },
        output: { type: "bars", items: [["12-01", 4], ["12-02", 6], ["12-03", 5], ["12-04", 7], ["12-05", 5], ["12-06", 3]] },
        code: "Counter(item['day'] for item in items)"
      }
    ]
  };

  S["8-B"] = {
    title: "摘要与自动分类", tool: "关键词规则 + 提取式摘要",
    steps: [
      {
        title: "① 抽取关键词",
        desc: "对标题和正文计数，取频率最高的词作为主题线索。",
        tool: "词频", input: { type: "text", text: "“半导体产业链论坛在沪举行，聚焦芯片设计与制造”" },
        output: { type: "tokens", tokens: ["半导体", "产业链", "论坛", "芯片", "设计", "制造"] }
      },
      {
        title: "② 规则分类",
        desc: "命中“半导体/芯片/AI”→科技；“赛事/夺冠”→体育。30 条样例全部分对。",
        tool: "关键词规则", input: { type: "text", text: "关键词集合 → 类别映射表" },
        output: { type: "flow", nodes: ["关键词", "匹配规则", "类别标签"], active: 2 },
        code: "if any(k in RULES['科技'] for k in keys): return '科技'"
      },
      {
        title: "③ 混淆矩阵",
        desc: "对角线全满，100% 准确——但这是规则与样例同源造成的，换个语料就会掉。",
        tool: "评估", input: { type: "text", text: "真实标签 vs 预测标签" },
        output: { type: "matrix", cols: ["政治", "经济", "文化", "体育", "科技"], rows: [["政治", [6, 0, 0, 0, 0]], ["经济", [0, 6, 0, 0, 0]], ["文化", [0, 0, 6, 0, 0]], ["体育", [0, 0, 0, 6, 0]], ["科技", [0, 0, 0, 0, 6]]] },
        code: "confusion_matrix(gold, pred)"
      }
    ]
  };

  // ============ 第 9 章 艺术 ============
  S["9-A"] = {
    title: "绘画风格聚类", tool: "颜色特征 + KMeans",
    steps: [
      {
        title: "① 提取颜色特征",
        desc: "从每幅图算 RGB 均值、对比度、饱和度。四位画家的合成图各有色彩倾向。",
        tool: "像素统计", input: { type: "text", text: "24 张合成图 → 每幅 9 维特征" },
        output: { type: "table", cols: ["样本", "R", "G", "B", "饱和度"], rows: [["莫奈_01", "143.3", "177.9", "175.0", "41.7"], ["梵高_01", "168.2", "142.5", "88.3", "96.4"], ["齐白石_01", "112.6", "138.2", "96.5", "52.1"]] },
        code: "features = [mean_rgb, contrast, saturation, ...]"
      },
      {
        title: "② Z-score 标准化",
        desc: "各特征量纲不同，先减均值除标准差，避免 R 通道主导距离。",
        tool: "标准化", input: { type: "text", text: "原始特征 → z = (x - μ) / σ" },
        output: { type: "scatter", points: [[-1.2, 0.8, 0], [-1.1, 0.9, 0], [1.3, -1.1, 1], [1.2, -1.0, 1], [0.1, 1.4, 2]], centers: [] },
        code: "z = (X - X.mean(0)) / X.std(0)"
      },
      {
        title: "③ 聚类与标签置换修正",
        desc: "KMeans 完美分成 4 簇，但簇号与画家名错位。按多数票重新命名后准确率 100%。",
        tool: "KMeans", input: { type: "text", text: "簇0~3 → 对照 gold 标签重新命名" },
        output: { type: "matrix", cols: ["莫奈", "梵高", "齐白石", "徐悲鸿"], rows: [["簇0", [6, 0, 0, 0]], ["簇1", [0, 6, 0, 0]], ["簇2", [0, 0, 6, 0]], ["簇3", [0, 0, 0, 6]]] },
        code: "label_map = majority_vote(cluster, gold)"
      }
    ]
  };

  S["9-B"] = {
    title: "三维文物转台", tool: "OBJ 网格 + SVG 帧",
    steps: [
      {
        title: "① 参数化生成网格",
        desc: "用旋转体公式生成花瓶的顶点与面，写出 OBJ。",
        tool: "OBJ", input: { type: "text", text: "轮廓曲线 r(y) → 绕 Y 轴旋转" },
        output: { type: "mesh", rows: 6 },
        code: "v = (r*cos θ, y, r*sin θ); f = (a,b,c)"
      },
      {
        title: "② 旋转 12 个角度",
        desc: "每隔 30° 渲染一帧，得到 12 张 SVG。",
        tool: "SVG", input: { type: "text", text: "θ = 0°,30°,…,330°" },
        output: { type: "flow", nodes: ["0°", "30°", "60°", "…", "330°"], active: 4 },
        code: "for k in range(12): render(theta=k*30)"
      },
      {
        title: "③ 播放器",
        desc: "HTML 里用 JS 定时切换帧，形成连续转动的文物转台。",
        tool: "HTML+JS", input: { type: "text", text: "12 张 SVG + setInterval" },
        output: { type: "code", lines: ["let i = 0;", "setInterval(() => {", "  frame.src = frames[i++ % 12];", "}, 120);"] },
        code: "setInterval(nextFrame, 120)"
      }
    ]
  };

  // ============ 第 10 章 历史 ============
  S["10-A"] = {
    title: "历史人物关系网络", tool: "图 + PageRank",
    steps: [
      {
        title: "① 关系表建图",
        desc: "人物之间的师生、唱和、同僚关系转成带权边。",
        tool: "CSV→图", input: { type: "table", cols: ["source", "target", "weight"], rows: [["苏轼", "辛弃疾", 3], ["欧阳修", "苏轼", 2], ["姜夔", "张炎", 2]] },
        output: { type: "network", nodes: [["苏轼", 10], ["辛弃疾", 6], ["欧阳修", 5], ["姜夔", 5], ["张炎", 5]], edges: [["苏轼", "辛弃疾", 3], ["欧阳修", "苏轼", 2], ["姜夔", "张炎", 2]] }
      },
      {
        title: "② PageRank 排序",
        desc: "苏轼 0.10548，接近第二名的两倍——他在宋代文人网络里是绝对枢纽。",
        tool: "PageRank", input: { type: "text", text: "d=0.85，加权迭代" },
        output: { type: "table", cols: ["人物", "PageRank", "加权度数"], rows: [["苏轼", "0.10548", "28"], ["辛弃疾", "0.05485", "14"], ["欧阳修", "0.04532", "11"], ["姜夔", "0.04495", "10"]] },
        code: "nx.pagerank(G, weight='weight')"
      },
      {
        title: "③ 结构解读",
        desc: "PageRank 高于度中心性说明苏轼不仅朋友多，而且连向他的人本身也重要。",
        tool: "判读", input: { type: "text", text: "PR 排名 vs 度数排名" },
        output: { type: "stat", stats: [["苏轼 PR", "0.10548"], ["第二名", "0.05485"], ["倍数", "1.92×"]] },
        code: "# 链接质量 > 链接数量"
      }
    ]
  };

  S["10-B"] = {
    title: "历史文本实体识别", tool: "词典 + 上下文规则",
    steps: [
      {
        title: "① 词典匹配",
        desc: "用《清史稿》样例文本，先按人名/地名/官职词典做最大正向匹配。",
        tool: "词典", input: { type: "text", text: "“乾隆命纪昀总裁《四库全书》，谕曰…”" },
        output: { type: "tokens", tokens: ["乾隆/PER", "纪昀/PER", "四库全书/BOOK", "总裁/OFF"] }
      },
      {
        title: "② 上下文规则消歧",
        desc: "“命…总裁”结构里，命后是受命者；同名地名需结合“于/至/在”判定。",
        tool: "规则", input: { type: "text", text: "命中候选 + 上下文窗口" },
        output: { type: "table", cols: ["实体", "类型", "依据"], rows: [["乾隆", "PER", "句首+命"], ["纪昀", "PER", "命后受事"], ["四库全书", "BOOK", "《》书名号"]] },
        code: "if prev == '命': type = 'PER'"
      },
      {
        title: "③ 输出标注文本",
        desc: "把识别结果写成带标签的文本，供后续关系抽取使用。",
        tool: "输出", input: { type: "text", text: "实体 + 位置 + 类型" },
        output: { type: "code", lines: ["[乾隆]PER 命 [纪昀]PER 总裁 [四库全书]BOOK", "谕曰：…"] },
        code: "annotated = replace(text, tag)"
      }
    ]
  };

  // ============ 第 11 章 传播 ============
  S["11-A"] = {
    title: "协同过滤推荐", tool: "余弦相似度 + 加权预测",
    steps: [
      {
        title: "① 评分矩阵",
        desc: "12 位用户对 8 个物品的评分，每人只评 5 项——稀疏是常态。",
        tool: "CSV", input: { type: "text", text: "ratings.csv：user,item,score" },
        output: { type: "matrix", cols: ["i01", "i02", "i03", "i04", "i05"], rows: [["u01", [5, 4, 0, 0, 3]], ["u02", [4, 5, 0, 2, 0]], ["u03", [0, 3, 4, 5, 0]]] }
      },
      {
        title: "② 算物品相似度",
        desc: "把每个物品看成评分向量，算余弦。i01 与 i03 相似度 1.0，评分模式完全一致。",
        tool: "余弦", input: { type: "text", text: "item vector a, b → cos(a,b)" },
        output: { type: "bars", items: [["i01-i03", 1.0], ["i01-i02", 0.976], ["i01-i04", 0.990], ["i01-i07", 0.690]] },
        code: "cos = dot(a,b) / (|a|*|b|)"
      },
      {
        title: "③ 预测并推荐",
        desc: "对未评分物品，用相似物品加权预测。留一法用 @3 评估（@10 会因候选不足必然满分）。",
        tool: "Top-N", input: { type: "text", text: "预测分 → 排序 → Top-10" },
        output: { type: "table", cols: ["物品", "预测分"], rows: [["i06", "4.72"], ["i03", "4.51"], ["i08", "3.98"]] },
        code: "pred = Σ sim(i,j)*r(u,j) / Σ sim"
      }
    ]
  };

  S["11-B"] = {
    title: "信息茧房可视化", tool: "熵 + 首位占比",
    steps: [
      {
        title: "① 采集每周兴趣分布",
        desc: "记录 12 周里各类内容的占比。第 1 周均匀分布（每类 0.2）。",
        tool: "CSV", input: { type: "text", text: "interest_drift.csv：week, category, share" },
        output: { type: "bars", items: [["A", 0.2], ["B", 0.2], ["C", 0.2], ["D", 0.2], ["E", 0.2]] }
      },
      {
        title: "② 计算熵",
        desc: "H = -Σ p log₂p。分布越均匀熵越高（2.3219），越集中熵越低。",
        tool: "熵公式", input: { type: "text", text: "p=[0.2,0.2,0.2,0.2,0.2]" },
        output: { type: "stat", stats: [["H(第1周)", "2.3219"], ["首位占比", "20%"], ["最大熵", "2.3219"]] },
        code: "H = -sum(p * log2(p) for p in shares)"
      },
      {
        title: "③ 12 周演化：茧房成形",
        desc: "首位占比从 20% 涨到 52%，熵持续下降——推荐算法把兴趣越收越窄。",
        tool: "折线", input: { type: "text", text: "12 周的 H 与 top_share" },
        output: { type: "line", points: [[1, 2.3219], [2, 2.3169], [3, 2.2916], [4, 2.2359], [5, 2.1639], [6, 2.0689]], labels: ["1", "2", "3", "4", "5", "6"] },
        code: "plot(weeks, entropy)"
      }
    ]
  };

  // ============ 第 12 章 元宇宙 ============
  S["12-A"] = {
    title: "虚拟展厅", tool: "数据驱动 HTML",
    steps: [
      {
        title: "① 展品数据",
        desc: "每件展品有名称、年代、说明、位置——内容与呈现分离。",
        tool: "JSON", input: { type: "text", text: "exhibits.json：6 件展品 × 5 字段" },
        output: { type: "table", cols: ["展品", "年代", "展区"], rows: [["青花瓷瓶", "明", "A 区"], ["青铜鼎", "商", "B 区"], ["水墨卷轴", "清", "C 区"]] }
      },
      {
        title: "② 布局计算",
        desc: "按展区把展品摆到展厅坐标系，生成墙面与展台。",
        tool: "布局", input: { type: "text", text: "exhibit → (x, y, z)" },
        output: { type: "mesh", rows: 4 }
      },
      {
        title: "③ 交互浏览",
        desc: "点击展品弹出详情，方向键在展厅移动——纯原生 JS，无框架。",
        tool: "JS", input: { type: "text", text: "展品节点 + 事件监听" },
        output: { type: "flow", nodes: ["点击展品", "读取元数据", "弹出详情卡"], active: 2 },
        code: "exhibit.onclick = showDetail"
      }
    ]
  };

  S["12-B"] = {
    title: "数字文物扫描流程", tool: "多角度帧 + OBJ",
    steps: [
      {
        title: "① 多角度拍摄",
        desc: "模拟 12 个角度的扫描照片，覆盖器物一圈。",
        tool: "扫描", input: { type: "text", text: "θ = 0°~330°，每 30° 一张" },
        output: { type: "flow", nodes: ["拍摄", "对齐", "拼接", "网格"], active: 0 }
      },
      {
        title: "② 提取轮廓拼合",
        desc: "从每张照片取轮廓线，拼成接触图（contact sheet）。",
        tool: "SVG", input: { type: "text", text: "12 张 SVG 帧" },
        output: { type: "mesh", rows: 5 }
      },
      {
        title: "③ 生成网格",
        desc: "轮廓采样点连成三角面，输出 fragment_mesh.obj。",
        tool: "OBJ", input: { type: "text", text: "剖面点 → 三角网格" },
        output: { type: "code", lines: ["v 0.12 0.34 0.56", "v 0.13 0.35 0.57", "f 1 2 3", "f 2 4 3"] },
        code: "write_obj(vertices, faces)"
      }
    ]
  };

  // ============ 第 13 章 创作 ============
  S["13-A"] = {
    title: "AI 辅助诗歌创作", tool: "提示词 → 初稿 → 定稿",
    steps: [
      {
        title: "① 设计提示词",
        desc: "明确主题、意象、体裁、语气。提示词越具体，输出越可控。",
        tool: "提示词", input: { type: "text", text: "写一首关于数字时代的短诗，用“屏幕/像素/光”意象，语气克制" },
        output: { type: "code", lines: ["主题：数字时代的凝视", "意象：屏幕、像素、光", "体裁：自由诗，12 行内", "语气：克制、不抒情"] }
      },
      {
        title: "② 初稿与人工修改",
        desc: "对照初稿和定稿，改动集中在删去抽象词、换上具体物象。",
        tool: "对照", input: { type: "text", text: "poem_draft.md vs poem_final.md" },
        output: { type: "table", cols: ["位置", "初稿", "定稿"], rows: [["第3行", "无尽的虚无", "像素暗下去的那一格"], ["第7行", "光的河流", "屏保亮到第七格"]] }
      },
      {
        title: "③ 工作流沉淀",
        desc: "把“提示词—初稿—修改—定稿”存成流程，可复用、可追溯。",
        tool: "归档", input: { type: "text", text: "四份文件 + 修改说明" },
        output: { type: "flow", nodes: ["提示词", "初稿", "修改", "定稿"], active: 3 },
        code: "save_workflow(prompt, draft, final)"
      }
    ]
  };

  S["13-B"] = {
    title: "小说世界观构建", tool: "要素覆盖检查",
    steps: [
      {
        title: "① 写世界观草稿",
        desc: "设定地理、历史、技术、冲突四类要素，合计超过 500 字。",
        tool: "写作", input: { type: "text", text: "worldview_draft.md：岚屿 / 纸禁区 / 焚档令 / 影子馆…" },
        output: { type: "stat", stats: [["字数", "≥500"], ["要素类别", "4"], ["设定条目", "12"]] }
      },
      {
        title: "② 覆盖率检查",
        desc: "把设定关键词拿去首章里搜。“纸禁区”出现 2 次，“岚屿”0 次——落地不全。",
        tool: "关键词匹配", input: { type: "text", text: "12 个设定词 × novel_chapter1.md" },
        output: { type: "table", cols: ["要素", "关键词", "命中"], rows: [["地理", "岚屿", "0"], ["地理", "纸禁区", "2"], ["历史", "焚档令", "1"], ["历史", "archive", "2"]] },
        code: "coverage[kw] = text.count(kw)"
      },
      {
        title: "③ 回补未落地设定",
        desc: "“岚屿”在首章缺席，要么在正文补一笔，要么从设定里删掉——设定与正文必须对齐。",
        tool: "判读", input: { type: "text", text: "命中为 0 的关键词" },
        output: { type: "stat", stats: [["未落地", "岚屿"], ["建议", "正文补写或删去设定"], ["原则", "设定须在情节中显形"]] },
        code: "# 0 hits → revise"
      }
    ]
  };

  // ============ 第 14 章 伦理 ============
  S["14-A"] = {
    title: "AI 生成文本检测", tool: "句长 + 多样性 + 套语",
    steps: [
      {
        title: "① 提取语言特征",
        desc: "三列信号：平均句长、双字多样性、套语次数。套语密度是区分 AI 与人工的关键。",
        tool: "统计", input: { type: "text", text: "t01: 4 句，平均句长 25.0，双字多样性 0.9697，套语 9 次" },
        output: { type: "table", cols: ["样本", "平均句长", "双字多样性", "套语"], rows: [["t01(AI)", "25.0", "0.9697", "9"], ["t03(AI)", "32.67", "0.9588", "10"], ["t04(人工)", "20.5", "0.9877", "0"]] }
      },
      {
        title: "② 加权打分",
        desc: "套语多、多样性低、句长齐整 → 嫌疑分高。t03 得 88 分，t04 只有 17。",
        tool: "加权", input: { type: "text", text: "特征 → 嫌疑分" },
        output: { type: "bars", items: [["t03", 88], ["t01", 62], ["t05", 21], ["t04", 17]] },
        code: "score = w1*zlen + w2*zdiversity + w3*cliche"
      },
      {
        title: "③ 阈值判定与误判",
        desc: "阈值 50 判 AI。t02 实际是 AI 却只得 54 分边缘命中；规则法会有误判，不能当铁证。",
        tool: "判定", input: { type: "text", text: "score ≥ 50 → AI" },
        output: { type: "stat", stats: [["阈值", "50"], ["正确", "4/5"], ["t02", "54 分·边缘"]] },
        code: "label = 'AI' if score >= 50 else '人工'"
      }
    ]
  };

  S["14-B"] = {
    title: "应用隐私自查", tool: "权限清单复核",
    steps: [
      {
        title: "① 列出权限",
        desc: "把应用申请的权限、用途说明、是否必要整理成表。",
        tool: "CSV", input: { type: "text", text: "app_permissions.csv：权限 / 声明用途 / 必要性" },
        output: { type: "table", cols: ["权限", "声明用途", "必要性"], rows: [["通讯录", "找好友", "非必要"], ["位置", "签到", "必要"], ["相册", "头像", "必要"]] }
      },
      {
        title: "② 风险打分",
        desc: "“敏感 + 非必要 + 未明示用途”三项叠加风险最高。通讯录命中两条。",
        tool: "打分", input: { type: "text", text: "敏感等级 + 必要性 + 明示程度" },
        output: { type: "bars", items: [["通讯录", 9], ["短信", 8], ["位置", 4], ["相册", 2]] },
        code: "risk = sensitivity + (not necessary) + (not disclosed)"
      },
      {
        title: "③ 生成收紧建议",
        desc: "先关“非必要且未明示”的权限，再改为“使用时询问”。报告给出可操作顺序。",
        tool: "建议", input: { type: "text", text: "按风险降序排列" },
        output: { type: "flow", nodes: ["关闭非必要", "改使用时询问", "观察功能"], active: 0 },
        code: "suggestions = sorted(risks, reverse=True)"
      }
    ]
  };

  // ============ 第 15 章 出版 ============
  S["15-A"] = {
    title: "LaTeX 排版核查", tool: "结构与引用检查",
    steps: [
      {
        title: "① 检查文档结构",
        desc: "看是否具备 documentclass、begin/end document、章节命令。",
        tool: "文本检查", input: { type: "code", lines: ["\\documentclass{article}", "\\begin{document}", "\\section{引言}", "\\end{document}"] },
        output: { type: "table", cols: ["检查项", "结果"], rows: [["documentclass", "✓"], ["begin/end", "✓"], ["章节命令", "✓"], ["中文支持", "需 ctex"]] }
      },
      {
        title: "② 核对引用",
        desc: "正文 \cite 的键必须在 .bib 里存在，否则编译出问号。",
        tool: "正则", input: { type: "text", text: "正文 cite 键 ↔ references.bib" },
        output: { type: "stat", stats: [["引用次数", "8"], ["缺失键", "0"], ["未引用条目", "0"]] },
        code: "keys = re.findall(r'\\\\cite\\{([^}]+)\\}', tex)"
      },
      {
        title: "③ 输出清单",
        desc: "生成 latex_checklist.md，逐项打勾，交付前对照。",
        tool: "输出", input: { type: "text", text: "检查结果 → Markdown 清单" },
        output: { type: "code", lines: ["- [x] 结构完整", "- [x] 引用齐全", "- [ ] 需安装 ctex 才能编译中文"] },
        code: "write_checklist(results)"
      }
    ]
  };

  S["15-B"] = {
    title: "文献管理与引用核对", tool: "BibTeX 解析",
    steps: [
      {
        title: "① 解析条目",
        desc: "8 条文献：2 篇 article、6 本 book，按年份分布。",
        tool: "解析器", input: { type: "text", text: "references.bib：@article / @book 共 8 条" },
        output: { type: "table", cols: ["维度", "取值", "数量"], rows: [["条目总数", "all", "8"], ["类型", "article", "2"], ["类型", "book", "6"]] }
      },
      {
        title: "② 正文引用比对",
        desc: "逐条核对 cite 键与文献表，找出未引用和缺失项。",
        tool: "集合运算", input: { type: "text", text: "cited_keys vs bib_keys" },
        output: { type: "stat", stats: [["引用键", "8"], ["文献条目", "8"], ["差集", "空"]] },
        code: "missing = cited - bib; unused = bib - cited"
      },
      {
        title: "③ 生成参考文献页",
        desc: "生成 bibliography.html，按作者年份排序，可直接在浏览器查看。",
        tool: "HTML", input: { type: "text", text: "8 条 → 排好序的文献表" },
        output: { type: "table", cols: ["作者", "年份", "标题"], rows: [["曾军", "2023", "新大众文艺论"], ["李泽厚", "1999", "美的历程"]] }
      }
    ]
  };

  window.DH_STEPS_PART2 = S;
})();
