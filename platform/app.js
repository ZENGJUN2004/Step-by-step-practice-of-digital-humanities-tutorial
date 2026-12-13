/* 数字人文步步练平台 · 前端逻辑（零依赖，file:// 可用） */
(function () {
  "use strict";

  const M = window.DH_MANIFEST;
  if (!M) { document.body.innerHTML = "<p style='padding:40px'>清单未加载，请先运行 python platform/build_manifest.py</p>"; return; }

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const KEY = "dh-step-practice-v1";
  const KIND_LABEL = { html: "交互页面", svg: "矢量图", png: "位图", csv: "数据表", md: "文档", json: "数据", text: "文本", obj: "三维网格" };
  const KIND_GLYPH = { html: "◈", svg: "◇", png: "▧", csv: "▤", md: "▣", json: "{}", text: "≡", obj: "△" };

  // ---------- 状态 ----------
  let state = {
    view: "overview",
    chapter: null,
    labId: null,
    labPlayer: null,
    metaId: (window.DH_MANIFEST && M.metaProjects && M.metaProjects[0] && M.metaProjects[0].id) || "meta-hongloumeng",
    prevMetaView: null,
    prevMetaChapter: null,
    query: "",
    filter: "all",
    done: loadDone(),
  };

  function loadDone() {
    try { return new Set(JSON.parse(localStorage.getItem(KEY) || "[]")); }
    catch (_) { return new Set(); }
  }
  function saveDone() {
    try { localStorage.setItem(KEY, JSON.stringify([...state.done])); }
    catch (_) { /* file:// 下部分浏览器禁用存储，静默降级 */ }
  }
  function exKey(ex) { return ex.chapter + "/" + ex.id; }
  function allExercises() { return M.chapters.flatMap(c => c.exercises); }
  function allArtifacts() {
    return M.chapters.flatMap(c => c.exercises.flatMap(e => e.artifacts.map(a => ({ ...a, chapter: c.no, title: c.title, ex: e.id }))));
  }

  function toast(msg) {
    const t = $("#toast");
    t.textContent = msg; t.classList.add("show");
    clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove("show"), 1800);
  }

  // ---------- 进度 ----------
  function updateProgress() {
    const total = allExercises().length, n = state.done.size;
    $("#progressNum").textContent = n + "/" + total;
    $("#progressPct").textContent = "学习进度 " + Math.round(n / total * 100) + "%";
    $("#progressRing").style.strokeDashoffset = String(113 - 113 * n / total);
    $$(".ch-nav-item").forEach(el => {
      const id = el.dataset.ch;
      const ch = M.chapters.find(c => c.id === id);
      const d = ch.exercises.filter(e => state.done.has(exKey(e))).length;
      el.classList.toggle("done", d === ch.exercises.length);
      $(".ch-dot", el).textContent = d + "/" + ch.exercises.length;
    });
  }

  // ---------- 侧栏章节导航 ----------
  function buildChapterNav() {
    $("#chapterNav").innerHTML = M.chapters.map(c => `
      <button class="ch-nav-item" data-ch="${c.id}">
        <span class="ch-num">${c.id}</span>
        <span>${esc(c.title)}</span>
        <span class="ch-dot">0/${c.exercises.length}</span>
      </button>`).join("");
    $$(".ch-nav-item").forEach(el => el.addEventListener("click", () => {
      openChapter(el.dataset.ch);
      if (window.innerWidth <= 860) $("#sidebar").classList.remove("open");
    }));
    updateProgress();
  }

  // ---------- 视图路由 ----------
  const VIEW_TITLES = { overview: "总览", meta: "综合项目", lab: "步骤实验室", labdetail: "步骤演示", chapters: "练习库", gallery: "产出物画廊", rubric: "评分量表", guide: "使用指南", chapter: "章节详情" };
  function setView(v) {
    if (state.labPlayer && v !== "labdetail") { state.labPlayer.stopAuto(); state.labPlayer = null; }
    state.view = v;
    $("#viewTitle").textContent = VIEW_TITLES[v] || v;
    $$(".nav-item").forEach(b => b.classList.toggle("active", b.dataset.view === v));
    render();
  }
  function render() {
    const c = $("#content");
    switch (state.view) {
      case "overview": c.innerHTML = viewOverview(); break;
      case "meta": c.innerHTML = viewMeta(); break;
      case "lab": c.innerHTML = viewLab(); break;
      case "labdetail": c.innerHTML = viewLabDetail(); break;
      case "chapters": c.innerHTML = viewChapters(); break;
      case "chapter": c.innerHTML = viewChapter(); break;
      case "gallery": c.innerHTML = viewGallery(); break;
      case "rubric": c.innerHTML = viewRubric(); break;
      case "guide": c.innerHTML = viewGuide(); break;
    }
    if (state.view === "labdetail") mountLabPlayer();
    bindDynamic();
    $("#content").scrollTop = 0;
  }

  // ---------- 总览 ----------
  function viewOverview() {
    const arts = allArtifacts();
    const kinds = {};
    arts.forEach(a => kinds[a.kind] = (kinds[a.kind] || 0) + 1);
    const q = state.query.trim();
    let chapters = M.chapters;
    if (q) chapters = chapters.filter(c =>
      (c.title + c.topic + c.tag + c.textbook + c.exercises.map(e => e.title + e.tool + e.goal).join(" ")).toLowerCase().includes(q.toLowerCase()));
    const readyMeta = (M.metaProjects || []).filter(p => p.present);
    return `
      <div class="hero">
        <h1>${esc(M.meta.title)}</h1>
        <p>${esc(M.meta.subtitle)}。学习路径：先分步学习（步骤实验室、章节），学完后再进综合项目做贯通训练。</p>
        <div class="hero-tags">
          <span class="hero-tag">✓ 27 个脚本已验证</span>
          <span class="hero-tag">✓ ${M.meta.artifacts} 个产出物</span>
          <span class="hero-tag">✓ 4 个综合项目</span>
          <span class="hero-tag">✓ 无 CDN / 无瓦片</span>
          <span class="hero-tag">清单生成于 ${esc(M.meta.built)}</span>
        </div>
      </div>
      <div class="path-banner">
        <span class="path-step s1">① 分步学习 · 步骤实验室 / 练习库</span>
        <span class="path-arrow">→</span>
        <span class="path-step s2">② 综合训练 · 综合项目（红楼梦 / 诗人 / 新闻 / 文物）</span>
      </div>
      <div class="stats">
        <div class="stat"><div class="stat-val a">${M.meta.chapters}</div><div class="stat-label">章节</div></div>
        <div class="stat"><div class="stat-val b">${M.meta.exercises}</div><div class="stat-label">练习项目</div></div>
        <div class="stat"><div class="stat-val c">${M.meta.artifacts}</div><div class="stat-label">产出物文件</div></div>
        <div class="stat"><div class="stat-val">${readyMeta.length}</div><div class="stat-label">综合项目</div></div>
      </div>
      <button class="lab-banner" data-view="lab">
        <span class="lab-banner-ico">▶</span>
        <span class="lab-banner-text"><strong>第一步 · 分步学习</strong><small>27 项练习 × 81 个步骤，点击逐步演示算法的中间过程</small></span>
        <span class="lab-banner-go">开始演示 →</span>
      </button>
      <div class="sec-head"><h2>分步学习 · 章节导航</h2><div class="line"></div><span class="hint">${q ? "搜索：" + esc(q) : "点击进入章节详情"}</span></div>
      ${chapters.length ? `<div class="card-grid">${chapters.map(chapterCard).join("")}</div>`
        : `<div class="empty"><div class="big">⌕</div>没有匹配的章节，换个关键词试试。</div>`}
      ${readyMeta.length ? `
      <div class="sec-head"><h2>第二步 · 综合项目训练</h2><div class="line"></div><span class="hint">学完分步练习后，把多个工具拼成一条数据流</span></div>
      <div class="meta-cards">
        ${readyMeta.map(p => `<button class="meta-card" data-meta-goto="${esc(p.id)}">
          <span class="meta-card-ico">◈</span>
          <strong>${esc(p.title)}</strong>
          <span class="meta-card-sub">${esc(p.subtitle)}</span>
          <span class="meta-card-foot">${p.steps.length} 步 · ${p.artifacts.length} 产物 · 进入 →</span>
        </button>`).join("")}
      </div>` : ""}
    `;
  }
  // ---------- 综合项目（4 个，可切换） ----------
  function activeMeta() {
    const list = M.metaProjects || (M.metaProject ? [M.metaProject] : []);
    return list.find(p => p.id === state.metaId) || list[0] || { present: false };
  }
  function metaMetrics(mp) {
    const m = mp.metrics || {};
    // 不同项目的指标键不同，按存在性挑选最多 4 个有代表性的展示
    const cand = [];
    if (m.chapters) cand.push([m.chapters, "回语料"]);
    if (m.tokens) cand.push([m.tokens, "token"]);
    if (m.characters) cand.push([m.characters, "人物"]);
    if (m.relations) cand.push([m.relations, "关系"]);
    if (m.top_character) cand.push([m.top_character, "核心人物"]);
    if (m.poems) cand.push([m.poems, "首诗"]);
    if (m.poets) cand.push([m.poets, "位诗人"]);
    if (m.trajectory_points) cand.push([m.trajectory_points, "地理节点"]);
    if (m.topics) cand.push([m.topics, "主题簇"]);
    if (m.news) cand.push([m.news, "条新闻"]);
    if (m.days) cand.push([m.days, "天"]);
    if (m.entities) cand.push([m.entities, "实体"]);
    if (m.scan_angles) cand.push([m.scan_angles, "采集视角"]);
    if (m.turntable_frames) cand.push([m.turntable_frames, "旋转帧"]);
    if (m.style_samples) cand.push([m.style_samples, "风格样本"]);
    if (m.style_accuracy != null) cand.push([Math.round(m.style_accuracy * 100) + "%", "聚类准确率"]);
    if (m.classified_correct != null && m.news) cand.push([Math.round(m.classified_correct / m.news * 100) + "%", "分类准确率"]);
    if (m.bib_entries) cand.push([m.bib_entries, "条文献"]);
    return cand.slice(0, 4);
  }
  function viewMeta() {
    const list = M.metaProjects || (M.metaProject ? [M.metaProject] : []);
    const ready = list.filter(p => p.present);
    if (!ready.length) return `<div class="empty"><div class="big">◈</div>综合项目尚未生成。请先运行各 meta-* 目录的 run_pipeline.py 与 <code>python platform/build_manifest.py</code>。</div>`;
    const mp = activeMeta();
    const m = mp.metrics || {};
    const byName = Object.fromEntries((mp.artifacts || []).map(a => [a.name, a]));
    const metrics = metaMetrics(mp);
    const gallery = (mp.artifacts || []).find(a => a.name === "final_gallery.html");
    return `
      <div class="meta-switch">
        ${ready.map(p => `<button class="meta-tab ${p.id === mp.id ? "active" : ""}" data-meta="${esc(p.id)}">
          <span class="meta-tab-ico">◈</span>
          <span class="meta-tab-title">${esc(p.title)}</span>
          <span class="meta-tab-sub">${p.steps.length} 步 · ${p.artifacts.length} 产物</span>
        </button>`).join("")}
      </div>
      ${metaBackButton()}
      <div class="hero">
        <h1>${esc(mp.title)}</h1>
        <p>${esc(mp.subtitle)}。每个练习的算法被抽出，围绕同一主题依次调用：上一个工具的输出成为下一个工具的输入，最终打包成可逛的展厅与报告。</p>
        <div class="hero-tags">
          <span class="hero-tag">◈ ${mp.steps.length} 步调用链</span>
          ${metrics.map(([v, l]) => `<span class="hero-tag">${esc(String(v))} ${esc(l)}</span>`).join("")}
          <span class="hero-tag">零第三方依赖</span>
        </div>
      </div>
      <div class="prose" style="margin-bottom:14px"><p style="color:var(--dim)">※ 综合项目是「先分步、后综合」学习路径的最后一环。建议先完成相关章节的分步练习（步骤实验室 → 章节详情），再进入本训练看数据流贯通。</p></div>
      ${gallery ? `<button class="lab-banner" data-preview-meta="final_gallery.html">
        <span class="lab-banner-ico">◈</span>
        <span class="lab-banner-text"><strong>进入综合展厅</strong><small>全部步骤产物的最终汇总，点击展品查看每一步做了什么</small></span>
        <span class="lab-banner-go">打开展厅 →</span>
      </button>` : ""}
      <div class="sec-head"><h2>数据流调用链</h2><div class="line"></div><span class="hint">${mp.steps.length} 步依次执行，箭头标注数据如何流转</span></div>
      <div class="meta-flow">
        ${mp.steps.map((s, i) => `
          <div class="meta-step">
            <div class="meta-step-head">
              <span class="meta-step-no">${esc(s.no)}</span>
              <span class="meta-step-tool">${esc(s.tool)}</span>
            </div>
            <div class="meta-step-body">
              <div class="meta-step-row"><span class="k">做什么</span><span class="v">${esc(s.what)}</span></div>
              <div class="meta-step-row"><span class="k">输入</span><span class="v">${esc(s.input)}</span></div>
              <div class="meta-step-row"><span class="k">输出</span><span class="v">${esc(s.output)}</span></div>
              ${s.files.length ? `<div class="meta-step-files">${s.files.map(fn => {
                // files 里可能是子目录名（如 scan_photos/photo_01.svg），用 name 精确匹配或取 basename
                const a = byName[fn] || (mp.artifacts || []).find(x => x.name.split("/").pop() === fn.split("/").pop());
                return a ? `<button class="meta-file" data-preview-meta="${esc(a.name)}"><span class="glyph ${esc(a.kind)}">${esc(KIND_GLYPH[a.kind] || "▤")}</span>${esc(a.name)}</button>` : "";
              }).join("")}</div>` : ""}
            </div>
            ${i < mp.steps.length - 1 ? `<div class="meta-arrow">↓ 数据流转</div>` : ""}
          </div>`).join("")}
      </div>
      <div class="sec-head"><h2>关键指标</h2><div class="line"></div></div>
      <div class="stats">
        ${metrics.length ? metrics.map(([v, l], i) => `<div class="stat"><div class="stat-val ${["a","b","c"][i % 3] || ""}">${esc(String(v))}</div><div class="stat-label">${esc(l)}</div></div>`).join("") : `<div class="empty">暂无指标</div>`}
      </div>
      <div class="sec-head"><h2>综合研究报告</h2><div class="line"></div>
        <button class="link-btn" data-preview-meta="report.md">在弹层中阅读</button></div>
      <div class="prose md-body meta-report">${mdToHtml(mp.report || "（暂无报告）")}</div>
    `;
  }
  // 综合项目页：从章节"下一步"跳转时显示返回键，回退到来源章节或练习库
  function metaBackButton() {
    if (!state.prevMetaView) return "";
    const label = state.prevMetaView === "chapter" ? "← 返回章节" : "← 返回练习库";
    return `<button class="back-btn" data-meta-back style="margin-bottom:14px">${label}</button>`;
  }
  // ---------- 步骤实验室 ----------
  function allSteps() {
    return Object.assign({}, window.DH_STEPS_PART1 || {}, window.DH_STEPS_PART2 || {});
  }
  function findExercise(id) {
    const map = Object.assign({}, window.DH_STEPS_PART1 || {}, window.DH_STEPS_PART2 || {});
    const ex = map[id];
    if (!ex) return null;
    const ch = M.chapters.find(c => c.exercises.some(e => e.id === id));
    return { ...ex, id, no: ch ? ch.no : "", chapterTitle: ch ? ch.title : "" };
  }
  function viewLab() {
    const map = Object.assign({}, window.DH_STEPS_PART1 || {}, window.DH_STEPS_PART2 || {});
    const q = state.query.trim().toLowerCase();
    let ids = Object.keys(map);
    if (q) ids = ids.filter(id => {
      const e = map[id];
      return (id + e.title + e.tool + e.steps.map(s => s.title + s.desc).join(" ")).toLowerCase().includes(q);
    });
    return `
      <div class="hero">
        <h1>步骤实验室</h1>
        <p>把每项练习拆成可点击推进的步骤：看清输入、工具、输出的每一步变化。图表由浏览器现场绘制，点“执行”观察中间状态，或让 27 项练习自动播放。</p>
        <div class="hero-tags"><span class="hero-tag">▶ ${ids.length} 项可演示</span><span class="hero-tag">共 ${Object.values(map).reduce((n, e) => n + e.steps.length, 0)} 个步骤</span><span class="hero-tag">参数与中间态实时呈现</span></div>
      </div>
      <div class="sec-head"><h2>选择一项练习</h2><div class="line"></div><span class="hint">${q ? "搜索：" + esc(state.query) : "点击进入分步演示"}</span></div>
      ${ids.length ? `<div class="lab-grid">${ids.map(id => {
        const e = map[id];
        const ch = M.chapters.find(c => c.exercises.some(x => x.id === id));
        return `<button class="lab-card" data-lab="${esc(id)}">
          <div class="lab-card-top"><span class="ex-id">${esc(id)}</span><span class="lab-card-ch">${ch ? esc(ch.no + " · " + ch.title) : ""}</span></div>
          <strong>${esc(e.title)}</strong>
          <span class="lab-card-tool">${esc(e.tool)}</span>
          <span class="lab-card-steps">${e.steps.length} 步 · 点击开始 ▶</span>
        </button>`;
      }).join("")}</div>` : `<div class="empty"><div class="big">⌕</div>没有匹配的演示。</div>`}
    `;
  }
  function viewLabDetail() {
    const ex = findExercise(state.labId);
    if (!ex) return `<div class="empty">演示不存在 <button class="mark-btn" data-view="lab">返回实验室</button></div>`;
    return `
      <div class="chapter-head">
        <button class="back-btn" data-view="lab">← 返回实验室</button>
        <div><span class="ex-id">${esc(ex.id)}</span>
          <h1 style="display:inline;margin-left:10px">${esc(ex.title)}</h1>
          <div class="meta">${esc(ex.no)} ${esc(ex.chapterTitle)} · ${esc(ex.tool)} · ${ex.steps.length} 个步骤</div>
        </div>
      </div>
      <div id="labMount"></div>
    `;
  }
  function mountLabPlayer() {
    const ex = findExercise(state.labId);
    if (ex && window.DH_LAB) {
      state.labPlayer = window.DH_LAB.makePlayer(ex, $("#labMount"));
    }
  }

  function chapterCard(c) {
    const done = c.exercises.filter(e => state.done.has(exKey(e))).length;
    const arts = c.exercises.reduce((n, e) => n + e.artifacts.length, 0);
    return `
      <div class="card" data-open-chapter="${c.id}">
        <div class="card-top"><span class="card-no">${c.no}</span><span class="card-tag">${esc(c.tag)}</span></div>
        <h3>${esc(c.title)}</h3>
        <div class="topic">${esc(c.topic)}</div>
        <div class="textbook">对应 ${esc(c.textbook)}</div>
        <div class="card-meta">
          <span>练习 <b>${c.exercises.length}</b></span>
          <span>产出物 <b>${arts}</b></span>
          <span>完成 <b>${done}/${c.exercises.length}</b></span>
        </div>
        <div class="card-progress" style="width:${done / c.exercises.length * 100}%"></div>
      </div>`;
  }

  // ---------- 练习库（按筛选列出所有练习） ----------
  function viewChapters() {
    const tags = ["all", ...new Set(M.chapters.map(c => c.tag))];
    const q = state.query.trim().toLowerCase();
    let list = allExercises();
    if (state.filter !== "all") list = list.filter(e => e.tag === state.filter);
    if (q) list = list.filter(e => (e.title + e.goal + e.tool + e.cmd + e.chapter).toLowerCase().includes(q));
    const chMap = Object.fromEntries(M.chapters.map(c => [c.id, c]));
    return `
      <div class="filters" id="tagFilters">
        ${tags.map(t => `<button class="filter-chip ${state.filter === t ? "active" : ""}" data-filter="${esc(t)}">${t === "all" ? "全部学科" : esc(t)}</button>`).join("")}
      </div>
      <div class="sec-head"><h2>练习清单</h2><div class="line"></div><span class="hint">共 ${list.length} 项${q ? "（搜索：" + esc(state.query) + "）" : ""}</span></div>
      ${list.length ? list.map(e => {
        const c = chMap[e.chapter];
        return `<div class="exercise">
          <div class="ex-head"><span class="ex-id">${e.id}</span><h3>${esc(e.title)}</h3><span class="card-tag">${c.no} · ${esc(c.title)}</span></div>
          <div class="ex-body">
            <div class="ex-row"><span class="k">目标</span><span class="v">${esc(e.goal)}</span></div>
            <div class="ex-row"><span class="k">工具</span><span class="v">${esc(e.tool)}</span></div>
            <div class="ex-row"><span class="k">教材</span><span class="v">${esc(c.textbook)}</span></div>
            <div class="cmd"><code>${esc(e.cmd)}</code><button class="copy-btn" data-copy="${esc(e.cmd)}">复制</button></div>
            ${artifactGrid(e)}
          </div>
          <div class="ex-foot">${markButton(e)}</div>
        </div>`;
      }).join("") : `<div class="empty"><div class="big">⌕</div>没有匹配的练习。</div>`}
    `;
  }

  // ---------- 章节详情 ----------
  function openChapter(id) {
    state.chapter = id; setView("chapter");
  }
  function viewChapter() {
    const c = M.chapters.find(x => x.id === state.chapter);
    if (!c) return `<div class="empty">章节不存在</div>`;
    return `
      <div class="chapter-head">
        <button class="back-btn" data-view="chapters">← 返回练习库</button>
        <div><div class="card-no" style="display:inline-block">${c.no}</div>
          <h1>${esc(c.title)}</h1>
          <div class="meta">${esc(c.topic)} · 对应 ${esc(c.textbook)} · ${c.exercises.length} 项练习</div>
        </div>
      </div>
      ${c.exercises.map(e => `<div class="exercise" id="ex-${e.id.replace(/[^a-z0-9]/gi, "")}">
        <div class="ex-head"><span class="ex-id">${e.id}</span><h3>${esc(e.title)}</h3></div>
        <div class="ex-body">
          <div class="ex-row"><span class="k">目标</span><span class="v">${esc(e.goal)}</span></div>
          <div class="ex-row"><span class="k">工具</span><span class="v">${esc(e.tool)}</span></div>
          <div class="cmd"><code>${esc(e.cmd)}</code><button class="copy-btn" data-copy="${esc(e.cmd)}">复制</button></div>
          ${artifactGrid(e)}
        </div>
        <div class="ex-foot">${markButton(e)}</div>
      </div>`).join("")}
      <div class="sec-head"><h2>下一步 · 综合项目</h2><div class="line"></div><span class="hint">学完本章分步练习后，进综合项目做贯通训练</span></div>
      <div class="meta-cards">
        ${(M.metaProjects || []).filter(p => p.present).map(p => `<button class="meta-card" data-meta-open="${esc(p.id)}">
          <span class="meta-card-ico">◈</span>
          <strong>${esc(p.title)}</strong>
          <span class="meta-card-sub">${esc(p.subtitle)}</span>
          <span class="meta-card-foot">${p.steps.length} 步 · ${p.artifacts.length} 产物 · 进入 →</span>
        </button>`).join("")}
      </div>
    `;
  }
  function artifactGrid(e) {
    if (!e.artifacts.length) return `<div class="art-title">产出物：无</div>`;
    return `<div class="art-title">产出物 · ${e.artifacts.length} 个（点击查看）</div>
      <div class="art-grid">${e.artifacts.map((a, i) => `
        <div class="art" data-preview="${e.chapter}:${e.id}:${i}">
          <div class="art-thumb">${thumb(a)}</div>
          <div class="art-name" title="${esc(a.name)}">${esc(a.name)}</div>
          <div class="art-kind">${esc(KIND_LABEL[a.kind] || a.kind)} · ${fmtSize(a.size)}</div>
        </div>`).join("")}</div>`;
  }
  // 内联内容优先：file:// 与 WorkBuddy 预览服务（/static-html/）下都不发路径请求
  function imgSrc(a) {
    if (a.kind === "svg" && a.content) return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(a.content);
    if (a.kind === "png" && a.content) return a.content; // 已是 data URI
    return a.path; // 降级：老清单无 content 时用相对路径
  }
  function thumb(a) {
    if (a.kind === "svg" || a.kind === "png") return `<img src="${esc(imgSrc(a))}" alt="" loading="lazy">`;
    return `<span class="glyph ${esc(a.kind)}">${esc(KIND_GLYPH[a.kind] || "▤")}</span>`;
  }
  function fmtSize(n) { return n < 1024 ? n + " B" : n < 1048576 ? (n / 1024).toFixed(1) + " KB" : (n / 1048576).toFixed(1) + " MB"; }
  function markButton(e) {
    const done = state.done.has(exKey(e));
    return `<button class="mark-btn ${done ? "done" : ""}" data-mark="${esc(e.chapter)}:${esc(e.id)}">${done ? "✓ 已完成 · 点击取消" : "○ 标记为已完成"}</button>`;
  }

  // ---------- 产出物画廊 ----------
  function viewGallery() {
    const q = state.query.trim().toLowerCase();
    let arts = allArtifacts();
    if (state.filter !== "all") arts = arts.filter(a => a.kind === state.filter);
    if (q) arts = arts.filter(a => (a.name + a.chapter + a.ex).toLowerCase().includes(q));
    const kinds = ["all", "html", "svg", "png", "csv", "md", "json", "text", "obj"];
    return `
      <div class="filters" id="kindFilters">
        ${kinds.map(k => `<button class="filter-chip ${state.filter === k ? "active" : ""}" data-filter="${esc(k)}">${k === "all" ? "全部类型" : (KIND_LABEL[k] || k)}</button>`).join("")}
      </div>
      <div class="sec-head"><h2>全部产出物</h2><div class="line"></div><span class="hint">${arts.length} 个文件</span></div>
      ${arts.length ? `<div class="gallery-grid">${arts.map((a, i) => `
        <div class="gallery-card" data-gallery="${i}">
          <div class="gallery-thumb">${thumb(a)}</div>
          <div class="gallery-info"><strong title="${esc(a.name)}">${esc(a.name)}</strong>
            <span>${a.chapter} · ${a.ex} · ${esc(KIND_LABEL[a.kind] || a.kind)}</span></div>
        </div>`).join("")}</div>` : `<div class="empty"><div class="big">⌕</div>没有匹配的文件。</div>`}
    `;
    function _noop() {}
  }

  // ---------- 评分量表 ----------
  function viewRubric() {
    return `<div class="prose md-body"><h2>五维评分量表</h2>${mdToHtml(M.rubric || "（暂无评分量表）")}</div>`;
  }

  // ---------- 使用指南 ----------
  function viewGuide() {
    return `<div class="prose md-body">
      <h2>使用指南</h2>
      <h3>学习路径 · 先分步、后综合</h3>
      <p>平台的导航顺序与教学逻辑一致：先分步学习（步骤实验室 → 练习库 → 产出物画廊），学完后再进入综合项目做贯通训练。</p>
      <ol>
        <li><strong>分步学习</strong>：进「步骤实验室」，选一项练习，点「执行」看输出如何一步步生成；可用「下一步 / 上一步」或「自动播放」走完全程。这是理解单个工具怎么工作最快的方式。</li>
        <li><strong>章节推进</strong>：左侧章节导航或总览卡片，逐章完成 14 章 27 项练习；「练习库」可按学科筛选，「产出物画廊」可按类型筛选。</li>
        <li><strong>综合训练</strong>：学完对应章节的分步练习后，进「综合项目」看多个工具如何串成一条数据流——红楼梦 6 步、诗人 6 步、新闻 8 步、文物 5 步，点每步产物查看真实结果。</li>
        <li><strong>预览与复现</strong>：点任意产出物缩略图，弹层内直接查看交互 HTML、SVG/PNG 图、CSV 表格或文本；复制练习卡片里的命令在对应章节目录用 Python 运行即可重新生成。</li>
      </ol>
      <h3>平台的边界</h3>
      <p>步骤实验室是<strong>教学级可视化</strong>：用 JavaScript 把每项练习的核心算法重画一遍，展示输入、工具、输出的中间状态，数值取自主力产出物；它本身不执行 Python。产出物画廊调用并展示练习库中<strong>已生成</strong>的文件。要真正重新计算，请运行对应的 <code>*_lite.py</code> 脚本；改完数据后运行 <code>python platform/build_manifest.py</code> 刷新平台。</p>
      <p>综合项目的数据流由 <code>meta-hongloumeng/run_pipeline.py</code> 在<strong>本机 Python</strong> 中真实执行：它导入六个练习的核心函数、贯通数据、生成产物，平台只展示这些已生成的产物，不在浏览器里跑 Python。换用真实语料后重跑该脚本即可重建整条链。</p>
      <h3>进度存储</h3>
      <p>「标记为已完成」的状态保存在浏览器 localStorage，仅本机可见；换浏览器或清理数据会丢失。平台不采集、不上传任何数据。</p>
      <h3>新增练习</h3>
      <p>在 <code>build_manifest.py</code> 的 <code>CHAPTERS</code> 列表加一项，把产出物放进该章 <code>output/</code>，重新生成清单即可。产出物按文件名前缀（如 <code>11a_</code> / <code>3b_</code>）自动归属到对应练习。</p>
      <h3>键盘</h3>
      <p>按 <code>/</code> 聚焦搜索框，<code>Esc</code> 关闭预览弹层。</p>
    </div>`;
  }

  // ---------- 极简 Markdown 渲染（评分量表用） ----------
  function mdToHtml(src) {
    const lines = src.split("\n");
    let out = "", inTable = false, tableRows = [];
    const flushTable = () => {
      if (!tableRows.length) return;
      const cells = tableRows.map(r => r.split("|").slice(1, -1).map(s => s.trim()));
      const head = cells[0], body = cells.slice(2);
      out += "<table><thead><tr>" + head.map(c => `<th>${inline(c)}</th>`).join("") + "</tr></thead><tbody>" +
        body.map(r => "<tr>" + r.map(c => `<td>${inline(c)}</td>`).join("") + "</tr>").join("") + "</tbody></table>";
      tableRows = []; inTable = false;
    };
    const inline = (s) => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    for (const raw of lines) {
      const line = raw.trimEnd();
      if (/^\|/.test(line)) { inTable = true; tableRows.push(line); continue; }
      if (inTable) flushTable();
      if (/^###\s/.test(line)) out += `<h3>${inline(line.slice(4))}</h3>`;
      else if (/^##\s/.test(line)) out += `<h3>${inline(line.slice(3))}</h3>`;
      else if (/^#\s/.test(line)) out += `<h2>${inline(line.slice(2))}</h2>`;
      else if (/^>\s?/.test(line)) out += `<blockquote>${inline(line.replace(/^>\s?/, ""))}</blockquote>`;
      else if (/^[-*]\s/.test(line)) out += `<li>${inline(line.slice(2))}</li>`;
      else if (/^\d+\.\s/.test(line)) out += `<li>${inline(line.replace(/^\d+\.\s/, ""))}</li>`;
      else if (line === "") out += "<br>";
      else out += `<p>${inline(line)}</p>`;
    }
    flushTable();
    return out;
  }

  // ---------- 产出物预览 ----------
  function findArtifact(spec, viaGallery) {
    if (viaGallery) {
      const q = state.query.trim().toLowerCase();
      let arts = allArtifacts();
      if (state.filter !== "all") arts = arts.filter(a => a.kind === state.filter);
      if (q) arts = arts.filter(a => (a.name + a.chapter + a.ex).toLowerCase().includes(q));
      return arts[Number(spec)];
    }
    const [ch, ex, idx] = spec.split(":");
    const e = M.chapters.find(c => c.id === ch).exercises.find(x => x.id === ex);
    return e.artifacts[Number(idx)];
  }
  function openPreview(a) {
    if (!a) return;
    $("#modalName").textContent = a.name;
    $("#modalKind").textContent = KIND_LABEL[a.kind] || a.kind;
    // HTML 用 blob URL 供「新窗口打开」：内联 srcdoc 不能作为 href
    let revoke = null;
    if (a.kind === "html" && a.content) {
      const blob = new Blob([a.content], { type: "text/html;charset=utf-8" });
      revoke = URL.createObjectURL(blob);
      $("#modalOpen").href = revoke;
    } else {
      $("#modalOpen").href = a.path;
    }
    if (openPreview._revoke) { URL.revokeObjectURL(openPreview._revoke); openPreview._revoke = null; }
    if (revoke) openPreview._revoke = revoke;
    const body = $("#modalBody");
    if (a.kind === "html") {
      // srcdoc 内联渲染，任何 base 路径下都能打开；清单里转义过的 </script> 会被浏览器还原。
      // 先整体写入再局部替换：整体替换会因前缀误伤 <script src= / <style 等标签而破坏文档
      body.innerHTML = `<iframe class="iframe-box" title="${esc(a.name)}"></iframe>`;
      body.firstElementChild.srcdoc = a.content || "";
    } else if (a.kind === "svg" || a.kind === "png") {
      body.innerHTML = `<div class="img-box"><img src="${esc(imgSrc(a))}" alt="${esc(a.name)}"></div>`;
    } else if (a.kind === "csv") {
      body.innerHTML = csvTable(a.content || "");
    } else if (a.kind === "md") {
      body.innerHTML = `<div class="prose md-body">${mdToHtml(a.content || "")}</div>`;
    } else if (a.kind === "json") {
      let pretty = a.content || "";
      try { pretty = JSON.stringify(JSON.parse(pretty), null, 2); } catch (_) {}
      body.innerHTML = `<pre class="raw">${esc(pretty)}</pre>`;
    } else {
      body.innerHTML = `<pre class="raw">${esc(a.content || "（二进制文件，请新窗口打开）")}</pre>`;
    }
    $("#modal").hidden = false;
  }
  function csvTable(text) {
    const rows = text.replace(/^\uFEFF/, "").split("\n").filter(r => r.trim()).map(r => parseCsvLine(r));
    if (!rows.length) return `<div class="empty">空文件</div>`;
    return `<div class="data-table-wrap"><table class="data-table"><thead><tr>${rows[0].map(c => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>` +
      rows.slice(1).map(r => "<tr>" + r.map(c => `<td>${esc(c)}</td>`).join("") + "</tr>").join("") + "</tbody></table></div>";
  }
  function parseCsvLine(line) {
    const out = []; let cur = "", quoted = false;
    for (let i = 0; i < line.length; i++) {
      const ch = line[i];
      if (ch === '"') { if (quoted && line[i + 1] === '"') { cur += '"'; i++; } else quoted = !quoted; }
      else if (ch === "," && !quoted) { out.push(cur); cur = ""; }
      else cur += ch;
    }
    out.push(cur); return out;
  }
  function closeModal() {
    $("#modal").hidden = true;
    $("#modalBody").innerHTML = "";
    if (openPreview._revoke) { URL.revokeObjectURL(openPreview._revoke); openPreview._revoke = null; }
  }

  // ---------- 事件绑定 ----------
  function bindStatic() {
    $$(".nav-item").forEach(b => b.addEventListener("click", () => {
      state.query = ""; $("#searchInput").value = ""; state.filter = "all";
      setView(b.dataset.view);
      if (window.innerWidth <= 860) $("#sidebar").classList.remove("open");
    }));
    $("#menuBtn").addEventListener("click", () => $("#sidebar").classList.toggle("open"));
    $("#themeBtn").addEventListener("click", () => {
      const cur = document.documentElement.getAttribute("data-theme");
      document.documentElement.setAttribute("data-theme", cur === "light" ? "dark" : "light");
    });
    $("#searchInput").addEventListener("input", e => {
      state.query = e.target.value;
      if (state.view === "chapter") setView("chapters");
      else if (state.view === "labdetail") setView("lab");
      else render();
    });
    document.addEventListener("keydown", e => {
      if (e.key === "/" && document.activeElement !== $("#searchInput")) { e.preventDefault(); $("#searchInput").focus(); }
      if (e.key === "Escape") closeModal();
    });
    $$("[data-close]").forEach(el => el.addEventListener("click", closeModal));
    $("#resetProgress").addEventListener("click", () => {
      if (confirm("确定清空全部学习进度？")) { state.done.clear(); saveDone(); updateProgress(); render(); toast("进度已清空"); }
    });
  }
  function bindDynamic() {
    $$("[data-open-chapter]").forEach(el => el.addEventListener("click", () => openChapter(el.dataset.openChapter)));
    $$("[data-lab]").forEach(el => el.addEventListener("click", () => {
      if (state.labPlayer) { state.labPlayer.stopAuto(); state.labPlayer = null; }
      state.labId = el.dataset.lab; setView("labdetail");
    }));
    $$("[data-view]").forEach(el => { if (!el.classList.contains("nav-item")) el.addEventListener("click", () => setView(el.dataset.view)); });
    $$("[data-filter]").forEach(el => el.addEventListener("click", () => { state.filter = el.dataset.filter; render(); }));
    $$("[data-copy]").forEach(el => el.addEventListener("click", () => {
      const text = el.dataset.copy;
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(() => toast("命令已复制")).catch(() => fallbackCopy(text));
      else fallbackCopy(text);
    }));
    $$("[data-mark]").forEach(el => el.addEventListener("click", () => {
      const [ch, ex] = el.dataset.mark.split(":");
      const key = ch + "/" + ex;
      if (state.done.has(key)) state.done.delete(key); else state.done.add(key);
      saveDone(); updateProgress(); render();
    }));
    $$("[data-preview]").forEach(el => el.addEventListener("click", () => {
      openPreview(findArtifact(el.dataset.preview, false));
    }));
    $$("[data-preview-meta]").forEach(el => el.addEventListener("click", () => {
      const name = el.dataset.previewMeta;
      const mp = activeMeta();
      const a = (mp.artifacts || []).find(x => x.name === name);
      openPreview(a);
    }));
    $$(".meta-tab").forEach(el => el.addEventListener("click", () => {
      state.metaId = el.dataset.meta; render();
    }));
    $$("[data-meta-open]").forEach(el => el.addEventListener("click", () => {
      const id = el.dataset.metaOpen;
      state.metaId = id;
      // 从章节页"下一步"跳综合项目时，记录来源以便返回
      if (state.view === "chapter") {
        state.prevMetaView = "chapter";
        state.prevMetaChapter = state.chapter;
      } else if (state.view && state.view !== "meta") {
        state.prevMetaView = state.view;
        state.prevMetaChapter = null;
      } else {
        state.prevMetaView = null;
        state.prevMetaChapter = null;
      }
      setView("meta");
    }));
    $$("[data-meta-back]").forEach(el => el.addEventListener("click", () => {
      const target = state.prevMetaView;
      const chapter = state.prevMetaChapter;
      state.prevMetaView = null;
      state.prevMetaChapter = null;
      if (target === "chapter" && chapter) {
        state.chapter = chapter;
        setView("chapter");
      } else if (target) setView(target);
      else setView("chapters");
    }));
    $$("[data-meta-goto]").forEach(el => el.addEventListener("click", () => {
      state.metaId = el.dataset.metaGoto;
      state.prevMetaView = null;
      state.prevMetaChapter = null;
      setView("meta");
    }));
    $$("[data-gallery]").forEach(el => el.addEventListener("click", () => {
      openPreview(findArtifact(el.dataset.gallery, true));
    }));
  }
  function fallbackCopy(text) {
    const ta = document.createElement("textarea"); ta.value = text; document.body.appendChild(ta);
    ta.select(); try { document.execCommand("copy"); toast("命令已复制"); } catch (_) { toast("复制失败，请手动选择"); }
    document.body.removeChild(ta);
  }

  // ---------- 启动 ----------
  bindStatic();
  buildChapterNav();
  setView("overview");
})();
