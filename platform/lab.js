/* 步骤实验室渲染引擎 · 零依赖 SVG/HTML
 * 把 steps.js 里的 view 描述画成可视化组件。
 */
(function () {
  "use strict";
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const PAL = ["#5eead4", "#818cf8", "#fbbf24", "#f472b6", "#34d399", "#60a5fa", "#c084fc", "#fb923c"];

  // ---------- 各视图渲染器 ----------
  const R = {};

  R.text = (v) => `<div class="lab-text">${esc(v.text)}</div>`;

  R.code = (v) => `<pre class="lab-code">${(v.lines || []).map(l => esc(l)).join("\n")}</pre>`;

  R.tokens = (v) => `<div class="lab-tokens">${(v.tokens || []).map((t, i) => {
    const color = PAL[i % PAL.length];
    return `<span class="lab-token" style="--tc:${color}">${esc(t)}</span>`;
  }).join("")}</div>`;

  R.table = (v) => {
    const cols = v.cols || [];
    const rows = v.rows || [];
    return `<div class="lab-table-wrap"><table class="lab-table"><thead><tr>${cols.map(c => `<th>${esc(c)}</th>`).join("")}</tr></thead>
      <tbody>${rows.map(r => "<tr>" + r.map(c => `<td>${esc(c)}</td>`).join("") + "</tr>").join("")}</tbody></table></div>`;
  };

  R.stat = (v) => `<div class="lab-stats">${(v.stats || []).map((s, i) => `
    <div class="lab-stat" style="--sc:${PAL[i % PAL.length]}">
      <div class="lab-stat-val">${esc(s[1])}</div><div class="lab-stat-key">${esc(s[0])}</div>
    </div>`).join("")}</div>`;

  R.bars = (v) => {
    const items = v.items || [];
    const signed = !!v.signed;
    if (signed) {
      const max = Math.max(...items.map(x => Math.abs(x[1]))) || 1;
      const mid = 50;
      return `<div class="lab-bars signed">${items.map((it, i) => {
        const pct = Math.abs(it[1]) / max * 46;
        const pos = it[1] >= 0;
        return `<div class="lab-bar-row"><span class="lab-bar-label">${esc(it[0])}</span>
          <span class="lab-bar-track"><span class="lab-bar-mid"></span>
          <span class="lab-bar-fill ${pos ? "pos" : "neg"}" style="width:${pct}%;${pos ? "left:" + mid + "%" : "right:" + mid + "%"};background:${pos ? PAL[0] : PAL[3]}"></span></span>
          <span class="lab-bar-val">${it[1] > 0 ? "+" : ""}${it[1]}</span></div>`;
      }).join("")}</div>`;
    }
    const max = Math.max(...items.map(x => x[1])) || 1;
    return `<div class="lab-bars">${items.map((it, i) => `
      <div class="lab-bar-row"><span class="lab-bar-label">${esc(it[0])}</span>
        <span class="lab-bar-track"><span class="lab-bar-fill" style="width:${it[1] / max * 100}%;background:${PAL[i % PAL.length]}"></span></span>
        <span class="lab-bar-val">${esc(it[1])}</span></div>`).join("")}</div>`;
  };

  R.line = (v) => {
    const pts = v.points || [];
    if (!pts.length) return "<div class='empty'>无数据</div>";
    const W = 560, H = 230, pad = 36;
    const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
    const xmin = Math.min(...xs), xmax = Math.max(...xs), ymin = Math.min(...ys), ymax = Math.max(...ys);
    const sy = ymax === ymin ? 1 : (H - 2 * pad) / (ymax - ymin);
    const sx = xmax === xmin ? 1 : (W - 2 * pad) / (xmax - xmin);
    const X = x => pad + (x - xmin) * sx;
    const Y = y => H - pad - (y - ymin) * sy;
    const d = pts.map((p, i) => `${i ? "L" : "M"}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(" ");
    const area = d + ` L${X(xmax)},${H - pad} L${X(xmin)},${H - pad} Z`;
    const labels = v.labels || [];
    return `<svg class="lab-svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet">
      <defs><linearGradient id="lg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${PAL[0]}" stop-opacity=".35"/><stop offset="1" stop-color="${PAL[0]}" stop-opacity="0"/></linearGradient></defs>
      ${[0, 1, 2, 3].map(i => `<line x1="${pad}" y1="${pad + i * (H - 2 * pad) / 3}" x2="${W - pad}" y2="${pad + i * (H - 2 * pad) / 3}" stroke="var(--line-soft)" stroke-width="1"/>`).join("")}
      <path d="${area}" fill="url(#lg)"/><path d="${d}" fill="none" stroke="${PAL[0]}" stroke-width="2.5" stroke-linejoin="round"/>
      ${pts.map((p, i) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4.5" fill="${PAL[i % PAL.length]}" stroke="var(--panel)" stroke-width="1.5"/>`).join("")}
      ${labels.map((l, i) => `<text x="${X(pts[i][0])}" y="${H - pad + 16}" text-anchor="middle" font-size="10" fill="var(--muted)">${esc(l)}</text>`).join("")}
      <text x="${pad}" y="${pad - 12}" font-size="10" fill="var(--dim)">${esc(v.ylabel || "")}</text>
    </svg>`;
  };

  R.scatter = (v) => {
    const pts = v.points || [], centers = v.centers || [];
    const all = pts.concat(centers.map(c => [c[0], c[1]]));
    if (!all.length) return "<div class='empty'>无数据</div>";
    const W = 520, H = 240, pad = 30;
    const xs = all.map(p => p[0]), ys = all.map(p => p[1]);
    const xmin = Math.min(...xs) - 0.5, xmax = Math.max(...xs) + 0.5;
    const ymin = Math.min(...ys) - 0.5, ymax = Math.max(...ys) + 0.5;
    const X = x => pad + (x - xmin) / (xmax - xmin || 1) * (W - 2 * pad);
    const Y = y => H - pad - (y - ymin) / (ymax - ymin || 1) * (H - 2 * pad);
    return `<svg class="lab-svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet">
      ${[0, 1, 2, 3].map(i => `<line x1="${pad}" y1="${pad + i * (H - 2 * pad) / 3}" x2="${W - pad}" y2="${pad + i * (H - 2 * pad) / 3}" stroke="var(--line-soft)"/>`).join("")}
      ${pts.map(p => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="6" fill="${PAL[(p[2] || 0) % PAL.length]}" fill-opacity=".85" stroke="var(--panel)" stroke-width="1"/>`).join("")}
      ${centers.map(c => `<g><rect x="${X(c[0]) - 7}" y="${Y(c[1]) - 7}" width="14" height="14" fill="none" stroke="var(--text)" stroke-width="2" transform="rotate(45 ${X(c[0])} ${Y(c[1])})"/><circle cx="${X(c[0])}" cy="${Y(c[1])}" r="2" fill="var(--text)"/></g>`).join("")}
    </svg>`;
  };

  R.network = (v) => {
    const nodes = v.nodes || [], edges = v.edges || [];
    const n = nodes.length || 1;
    const W = 560, H = 280, cx = W / 2, cy = H / 2, Rr = Math.min(W, H) * 0.38;
    const pos = nodes.map((nd, i) => {
      const a = (i / n) * Math.PI * 2 - Math.PI / 2;
      return { name: nd[0], w: nd[1], x: cx + Math.cos(a) * Rr, y: cy + Math.sin(a) * Rr };
    });
    const idx = Object.fromEntries(pos.map((p, i) => [p.name, i]));
    const maxW = Math.max(...edges.map(e => e[2] || 1), 1);
    return `<svg class="lab-svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet">
      ${edges.map(e => {
        const a = pos[idx[e[0]]], b = pos[idx[e[1]]];
        if (!a || !b) return "";
        return `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="var(--accent-2)" stroke-opacity=".5" stroke-width="${(e[2] / maxW * 3).toFixed(1)}"/>`;
      }).join("")}
      ${pos.map((p, i) => {
        const r = 8 + Math.sqrt((nodes[i][1] || 1)) * 1.6;
        return `<g><circle cx="${p.x}" cy="${p.y}" r="${r}" fill="${PAL[i % PAL.length]}" stroke="var(--panel)" stroke-width="2"/>
          <text x="${p.x}" y="${p.y + r + 13}" text-anchor="middle" font-size="10" fill="var(--muted)">${esc(p.name)}</text></g>`;
      }).join("")}
    </svg>`;
  };

  R.tree = (v) => {
    const toks = v.tokens || [], edges = v.edges || [];
    const W = Math.max(560, toks.length * 64), H = 200, pad = 30;
    const X = i => pad + i * (W - 2 * pad) / Math.max(toks.length - 1, 1);
    return `<div class="lab-table-wrap"><svg class="lab-svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMinYMid meet" style="min-width:${Math.min(W, 900)}px">
      ${edges.map((e, i) => {
        const x1 = X(e[0]), x2 = X(e[1]);
        const y = 78, arc = Math.abs(x2 - x1) < 40 ? 34 : 52;
        return `<g><path d="M${x1},${y} Q${(x1 + x2) / 2},${y - arc} ${x2},${y}" fill="none" stroke="${PAL[i % PAL.length]}" stroke-width="1.8"/>
          <text x="${(x1 + x2) / 2}" y="${y - arc - 4}" text-anchor="middle" font-size="9" fill="${PAL[i % PAL.length]}">${esc(e[2])}</text></g>`;
      }).join("")}
      ${toks.map((t, i) => `<g><rect x="${X(i) - 28}" y="120" width="56" height="28" rx="6" fill="var(--panel-2)" stroke="${PAL[i % PAL.length]}"/>
        <text x="${X(i)}" y="138" text-anchor="middle" font-size="11" fill="var(--text)">${esc(t)}</text></g>`).join("")}
    </svg></div>`;
  };

  R.matrix = (v) => {
    const cols = v.cols || [], rows = v.rows || [];
    const max = Math.max(...rows.flatMap(r => r[1] || []), 1);
    const heat = x => {
      const t = x / max;
      return `rgba(94,234,212,${(0.08 + t * 0.75).toFixed(2)})`;
    };
    return `<div class="lab-table-wrap"><table class="lab-table matrix"><thead><tr><th></th>${cols.map(c => `<th>${esc(c)}</th>`).join("")}</tr></thead>
      <tbody>${rows.map(r => `<tr><th>${esc(r[0])}</th>${(r[1] || []).map(x => `<td style="background:${heat(x)}">${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  };

  R.geo = (v) => {
    const pts = v.points || [], routes = v.routes || [];
    const W = 560, H = 240, pad = 30;
    const lons = pts.map(p => p[1]), lats = pts.map(p => p[2]);
    const lo0 = Math.min(...lons) - 2, lo1 = Math.max(...lons) + 2;
    const la0 = Math.min(...lats) - 2, la1 = Math.max(...lats) + 2;
    const X = lo => pad + (lo - lo0) / (lo1 - lo0 || 1) * (W - 2 * pad);
    const Y = la => H - pad - (la - la0) / (la1 - la0 || 1) * (H - 2 * pad);
    return `<svg class="lab-svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet">
      ${[0, 1, 2, 3].map(i => `<line x1="${pad}" y1="${pad + i * (H - 2 * pad) / 3}" x2="${W - pad}" y2="${pad + i * (H - 2 * pad) / 3}" stroke="var(--line-soft)"/>`).join("")}
      ${routes.map(rt => `<polyline points="${rt.map(p => `${X(p[0])},${Y(p[1])}`).join(" ")}" fill="none" stroke="${PAL[1]}" stroke-width="2" stroke-dasharray="5 3"/>`).join("")}
      ${pts.map((p, i) => `<g><circle cx="${X(p[1])}" cy="${Y(p[2])}" r="6" fill="${PAL[i % PAL.length]}" stroke="var(--panel)" stroke-width="1.5"/>
        <text x="${X(p[1])}" y="${Y(p[2]) - 11}" text-anchor="middle" font-size="10" fill="var(--muted)">${esc(p[0])}</text></g>`).join("")}
    </svg>`;
  };

  R.mesh = (v) => {
    const rows = v.rows || 4, W = 460, H = 220;
    let verts = "", faces = "";
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < rows; c++) {
        const x = 60 + c * (W - 120) / (rows - 1);
        const y = 30 + r * (H - 60) / (rows - 1);
        verts += `<circle cx="${x}" cy="${y}" r="3" fill="${PAL[(r + c) % PAL.length]}"/>`;
        if (r < rows - 1 && c < rows - 1) {
          const x2 = 60 + (c + 1) * (W - 120) / (rows - 1), y2 = 30 + (r + 1) * (H - 60) / (rows - 1);
          faces += `<path d="M${x},${y} L${x2},${y} L${x},${y2} Z M${x2},${y} L${x2},${y2} L${x},${y2} Z" fill="${PAL[(r + c) % PAL.length]}" fill-opacity=".12" stroke="${PAL[(r + c) % PAL.length]}" stroke-opacity=".45" stroke-width="1"/>`;
        }
      }
    }
    return `<svg class="lab-svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet">${faces}${verts}</svg>`;
  };

  R.flow = (v) => {
    const nodes = v.nodes || [], active = v.active == null ? -1 : v.active;
    return `<div class="lab-flow">${nodes.map((nd, i) => `
      ${i ? `<span class="lab-flow-arrow">→</span>` : ""}
      <span class="lab-flow-node ${i === active ? "on" : ""}" style="--fc:${PAL[i % PAL.length]}">${esc(nd)}</span>`).join("")}</div>`;
  };

  function renderView(v) {
    if (!v) return "<div class='empty'>无可视化数据</div>";
    const fn = R[v.type] || R.text;
    return fn(v);
  }

  // ---------- 步骤播放器 ----------
  function makePlayer(ex, container, opts) {
    opts = opts || {};
    const steps = ex.steps || [];
    let cur = 0, playing = null;
    container.innerHTML = `
      <div class="lab-player">
        <div class="lab-player-head">
          <div class="lab-player-title"><strong>${esc(ex.title)}</strong><span class="lab-tool-pill">${esc(ex.tool)}</span></div>
          <div class="lab-step-dots">${steps.map((s, i) => `<button class="lab-dot ${i === 0 ? "on" : ""}" data-step="${i}" title="${esc(s.title)}">${i + 1}</button>`).join("")}</div>
        </div>
        <div class="lab-stage">
          <div class="lab-step-title" id="labStepTitle"></div>
          <div class="lab-step-desc" id="labStepDesc"></div>
          <div class="lab-triple">
            <div class="lab-panel">
              <div class="lab-panel-label">输入 INPUT</div>
              <div class="lab-panel-body" id="labInput"></div>
            </div>
            <div class="lab-tool-col">
              <div class="lab-tool-name" id="labToolName"></div>
              <button class="lab-run-btn" id="labRun">执行 ▸</button>
              <pre class="lab-code" id="labCode"></pre>
            </div>
            <div class="lab-panel out">
              <div class="lab-panel-label">输出 OUTPUT</div>
              <div class="lab-panel-body" id="labOutput"></div>
            </div>
          </div>
        </div>
        <div class="lab-controls">
          <button class="lab-nav-btn" id="labPrev">← 上一步</button>
          <button class="lab-nav-btn primary" id="labNext">下一步 →</button>
          <button class="lab-nav-btn" id="labAuto">▶ 自动播放</button>
          <span class="lab-progress-text" id="labProg"></span>
        </div>
      </div>`;

    const el = (id) => container.querySelector("#" + id);
    function show(i) {
      cur = Math.max(0, Math.min(steps.length - 1, i));
      const s = steps[cur];
      el("labStepTitle").textContent = s.title;
      el("labStepDesc").textContent = s.desc;
      el("labInput").innerHTML = renderView(s.input);
      el("labToolName").textContent = s.tool || "工具";
      el("labCode").textContent = s.code || "";
      el("labOutput").innerHTML = `<div class="lab-output-idle">点击“执行”查看输出</div>`;
      container.querySelectorAll(".lab-dot").forEach((d, j) => d.classList.toggle("on", j === cur));
      el("labProg").textContent = `${cur + 1} / ${steps.length}`;
      el("labPrev").disabled = cur === 0;
      el("labNext").disabled = cur === steps.length - 1;
    }
    function run() {
      const s = steps[cur];
      const body = el("labOutput");
      body.classList.add("running");
      body.innerHTML = `<div class="lab-output-idle">计算中…</div>`;
      setTimeout(() => {
        body.classList.remove("running");
        body.innerHTML = renderView(s.output);
      }, 260);
    }
    container.querySelectorAll(".lab-dot").forEach(d => d.addEventListener("click", () => { stopAuto(); show(Number(d.dataset.step)); }));
    el("labRun").addEventListener("click", run);
    el("labPrev").addEventListener("click", () => { stopAuto(); show(cur - 1); });
    el("labNext").addEventListener("click", () => { stopAuto(); show(cur + 1); });
    function stopAuto() { if (playing) { clearInterval(playing); playing = null; el("labAuto").textContent = "▶ 自动播放"; } }
    el("labAuto").addEventListener("click", () => {
      if (playing) { stopAuto(); return; }
      el("labAuto").textContent = "❚❚ 暂停";
      run();
      playing = setInterval(() => {
        if (cur >= steps.length - 1) { stopAuto(); return; }
        show(cur + 1); run();
      }, 2200);
    });
    show(0);
    return { stopAuto };
  }

  window.DH_LAB = { renderView, makePlayer };
})();
