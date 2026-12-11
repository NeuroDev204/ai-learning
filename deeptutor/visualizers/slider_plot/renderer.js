// Renderer slider_plot: y = f(x; tham số) bằng SVG, mỗi tham số một thanh trượt.
// Tuỳ chọn "descent": quả bóng gradient descent lăn từng bước (StepPlayer).
// Biểu thức đi qua ExprLogic.compile (không eval). Chữ từ payload gán bằng textContent.
(function () {
  const E = window.ExprLogic;
  const root = document.getElementById("root");
  const SVGNS = "http://www.w3.org/2000/svg";
  const M = { l: 40, r: 30, t: 14, b: 28 }, SAMPLES = 400;
  let st = null; // {p, f, g, vals, yr, path, dstep, scale}
  let player = null;

  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  };
  const svg = (tag, attrs) => {
    const e = document.createElementNS(SVGNS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  };
  const post = (msg) => window.parent.postMessage(msg, "*");
  // Báo chiều cao nội dung, không dùng scrollHeight: nó ≥ chiều cao iframe nên host (cao = báo + 8px) phình mãi.
  const resize = () => post({ type: "deeptutor:visualization:resize", height: document.body.offsetHeight });
  const num = (v) => (Math.abs(v) >= 1e4 || (Math.abs(v) < 1e-3 && v !== 0) ? v.toExponential(1) : String(+v.toFixed(3)));
  const isNum = (v) => typeof v === "number" && Number.isFinite(v);

  function showError(msg) {
    if (player) { player.destroy(); player = null; }
    root.replaceChildren(el("div", "error", "Không vẽ được hình: " + msg));
    resize();
  }

  function niceTicks(lo, hi, n = 5) {
    const span = hi - lo, raw = span / n, mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const step = [1, 2, 5, 10].map((k) => k * mag).find((s) => span / s <= n) || 10 * mag;
    const out = [];
    for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9 * span; v += step) out.push(+v.toFixed(12));
    return out;
  }

  function samples(fn) {
    const [x0, x1] = st.p.x_range, out = [];
    for (let k = 0; k <= SAMPLES; k++) {
      const x = x0 + ((x1 - x0) * k) / SAMPLES;
      out.push([x, fn({ ...st.vals, x })]);
    }
    return out;
  }

  // Trục y tự căn theo giá trị hiện tại (5% đệm); giữ cố định khi kéo để thấy đường cong đổi.
  function autoY() {
    const ys = [st.f, st.g].filter(Boolean).flatMap((fn) => samples(fn).map((s) => s[1])).filter(isNum);
    if (!ys.length) return null;
    // Bỏ 1% hai đầu: gần cực (1/x, tan) vài mẫu rất lớn sẽ ép phần còn lại của đường cong thành đường thẳng.
    ys.sort((a, b) => a - b);
    let lo = ys[Math.floor(ys.length * 0.01)], hi = ys[Math.ceil(ys.length * 0.99) - 1];
    if (lo === hi) { lo -= 1; hi += 1; }
    const pad = (hi - lo) * 0.05;
    return [lo - pad, hi + pad];
  }

  function checkDescent(d, names) {
    if (d === undefined) return null;
    if (!d || typeof d !== "object") return "\"descent\" phải là {x0, lr, steps}.";
    if (!isNum(d.x0) || d.x0 < st.p.x_range[0] || d.x0 > st.p.x_range[1]) return "\"descent.x0\" phải là số nằm trong x_range.";
    if (!(isNum(d.lr) || (typeof d.lr === "string" && names.has(d.lr)))) return "\"descent.lr\" phải là số hoặc tên một tham số có thanh trượt.";
    if (!Number.isInteger(d.steps) || d.steps < 1 || d.steps > 100) return "\"descent.steps\" phải là số nguyên từ 1 đến 100.";
    return null;
  }

  function load(payload) {
    let p = payload;
    if (typeof p === "string") {
      try { p = JSON.parse(p); } catch { return showError("Dữ liệu gửi tới hình không phải JSON hợp lệ."); }
    }
    if (!p || typeof p !== "object") return showError("Thiếu dữ liệu cho hình.");
    if (!Array.isArray(p.params) || p.params.length < 1 || p.params.length > 4) return showError("Cần từ 1 đến 4 tham số trong \"params\".");
    const names = new Set();
    for (const q of p.params) {
      if (!q || typeof q.name !== "string" || q.name === "x" || names.has(q.name)) return showError(`Tên tham số "${q && q.name}" bị trùng hoặc đặt là x.`);
      if (!isNum(q.min) || !isNum(q.max) || !(q.min < q.max) || !isNum(q.value)) return showError(`Tham số "${q.name}" cần min < max và value là số.`);
      names.add(q.name);
    }
    if (!Array.isArray(p.x_range) || p.x_range.length !== 2 || !p.x_range.every(isNum) || !(p.x_range[0] < p.x_range[1]))
      return showError("\"x_range\" phải là [min, max] với min < max.");
    if (p.y_range !== undefined && (!Array.isArray(p.y_range) || p.y_range.length !== 2 || !p.y_range.every(isNum) || !(p.y_range[0] < p.y_range[1])))
      return showError("\"y_range\" phải là [min, max] với min < max.");
    let f, g = null;
    try { f = E.compile(p.expr, ["x", ...names]); } catch (e) { return showError(`Biểu thức "${p.expr}": ${e.message}`); }
    if (p.compare_expr) {
      try { g = E.compile(p.compare_expr, ["x", ...names]); } catch (e) { return showError(`Biểu thức so sánh "${p.compare_expr}": ${e.message}`); }
    }
    const vals = {};
    for (const q of p.params) vals[q.name] = Math.min(q.max, Math.max(q.min, q.value));
    if (player) { player.destroy(); player = null; }
    st = { p, f, g, vals, yr: null, path: null, dstep: 0, scale: null };
    const derr = checkDescent(p.descent, names);
    if (derr) return showError(derr);
    st.yr = p.y_range ? p.y_range.slice() : autoY();
    if (!st.yr) return showError("Hàm không có giá trị nào xác định trong khoảng x đã cho.");
    computePath();
    render();
    if (player) player.play();
  }

  function computePath() {
    const d = st.p.descent;
    if (!d) return;
    const lr = typeof d.lr === "string" ? st.vals[d.lr] : d.lr;
    st.path = window.DescentLogic.descentPath((x) => st.f({ ...st.vals, x }), d.x0, lr, d.steps, st.p.x_range);
  }

  // Vẽ theo bề rộng thật của khung để chữ trên trục giữ đúng cỡ (không co theo viewBox).
  function dims() {
    const W = Math.max(260, Math.floor(root.clientWidth || 600));
    return { W, H: Math.round(Math.min(360, Math.max(200, W * 0.56))) };
  }

  function pathFor(fn) {
    const { sx, sy, y0, y1 } = st.scale;
    const [x0, x1] = st.p.x_range;
    // Nhấc bút ở NaN và ở cực (xem curve.js); điểm quá xa khung bị kẹp để SVG không nhận số khổng lồ.
    const clampY = (y) => Math.min(y1 + 10 * (y1 - y0), Math.max(y0 - 10 * (y1 - y0), y));
    return window.CurveLogic.curveSegments((x) => fn({ ...st.vals, x }), x0, x1, SAMPLES, st.yr)
      .map((seg) => seg.map(([x, y], i) => (i ? "L" : "M") + sx(x).toFixed(2) + " " + sy(clampY(y)).toFixed(2)).join(""))
      .join("");
  }

  // Nhãn ngay trên đường: chọn điểm gần 85% bề ngang mà còn nằm trong khung.
  function curveLabel(fn, text, cls, below) {
    const [x0, x1] = st.p.x_range, [y0, y1] = st.yr;
    for (const t of [0.85, 0.75, 0.92, 0.6, 0.4, 0.2]) {
      const x = x0 + t * (x1 - x0), y = fn({ ...st.vals, x });
      if (isNum(y) && y > y0 && y < y1) {
        const lab = svg("text", { x: st.scale.sx(x), y: st.scale.sy(y) + (below ? 18 : -8), class: "clabel " + cls, "text-anchor": "middle" });
        lab.textContent = text;
        return lab;
      }
    }
    return null;
  }

  function plot() {
    const { W, H } = dims();
    const [x0, x1] = st.p.x_range, [y0, y1] = st.yr;
    const sx = (x) => M.l + ((x - x0) / (x1 - x0)) * (W - M.l - M.r);
    const sy = (y) => H - M.b - ((y - y0) / (y1 - y0)) * (H - M.t - M.b);
    st.scale = { sx, sy, y0, y1 };
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": `Đồ thị y = ${st.p.expr}` });
    const clip = svg("clipPath", { id: "area" });
    clip.append(svg("rect", { x: M.l, y: M.t, width: W - M.l - M.r, height: H - M.t - M.b }));
    s.append(clip);
    for (const t of niceTicks(x0, x1)) {
      const lab = svg("text", { x: sx(t), y: H - M.b + 18, class: "tick", "text-anchor": "middle" });
      lab.textContent = num(t); s.append(lab);
    }
    for (const t of niceTicks(y0, y1)) {
      s.append(svg("line", { x1: M.l, x2: W - M.r, y1: sy(t), y2: sy(t), class: "grid" }));
      const lab = svg("text", { x: M.l - 8, y: sy(t) + 4, class: "tick", "text-anchor": "end" });
      lab.textContent = num(t); s.append(lab);
    }
    if (x0 < 0 && x1 > 0) s.append(svg("line", { x1: sx(0), x2: sx(0), y1: M.t, y2: H - M.b, class: "axis" }));
    if (y0 < 0 && y1 > 0) s.append(svg("line", { x1: M.l, x2: W - M.r, y1: sy(0), y2: sy(0), class: "axis" }));
    if (st.g) s.append(svg("path", { d: pathFor(st.g), class: "curve cmp", "clip-path": "url(#area)" }));
    s.append(svg("path", { d: pathFor(st.f), class: "curve main", "clip-path": "url(#area)" }));
    const lm = curveLabel(st.f, "y", "main", false);
    if (lm) s.append(lm);
    if (st.g) { const lc = curveLabel(st.g, st.p.compare_label || "y₂", "cmp", true); if (lc) s.append(lc); }
    if (st.path) {
      const layer = svg("g", { class: "descent", "clip-path": "url(#area)" });
      layer.append(svg("g", { class: "trail" }));
      const ball = svg("circle", { r: 7, class: "ball" });
      layer.append(ball);
      s.append(layer);
    }
    return s;
  }

  // Bóng ở điểm thứ k; vệt = các điểm trước nối bằng đường nhảy mảnh.
  function drawDescent(animate) {
    const s = root.querySelector(".plot svg");
    if (!st.path || !s) return;
    const { sx, sy } = st.scale, pts = st.path.points, k = Math.min(st.dstep, pts.length - 1);
    const trail = s.querySelector(".trail");
    trail.replaceChildren();
    if (k > 0) trail.append(svg("polyline", { points: pts.slice(0, k + 1).map(([x, y]) => `${sx(x)},${sy(y)}`).join(" "), class: "hop" }));
    for (let i = 0; i < k; i++) trail.append(svg("circle", { cx: sx(pts[i][0]), cy: sy(pts[i][1]), r: 4, class: "dot" }));
    const ball = s.querySelector(".ball");
    ball.style.transition = animate ? "transform .4s ease" : "none";
    ball.style.transform = `translate(${sx(pts[k][0])}px, ${sy(pts[k][1])}px)`;
    const read = root.querySelector(".readout");
    if (read) {
      const end = st.dstep >= st.path.points.length - 1 + (st.path.stopped ? 1 : 0);
      read.textContent = st.path.stopped && end
        ? `lr quá lớn: bóng văng ra ngoài khung sau ${pts.length - 1} bước`
        : `bước ${k} · x = ${num(pts[k][0])} · f(x) = ${num(pts[k][1])}`;
      read.classList.toggle("warn", !!(st.path.stopped && end));
    }
  }

  // Có "stopped" thì thêm một bước cuối để báo bóng văng ra ngoài.
  const descentCount = () => st.path.points.length - 1 + (st.path.stopped ? 1 : 0);

  function link(text, onClick) {
    const b = el("button", "link", text);
    b.type = "button";
    b.addEventListener("click", onClick);
    return b;
  }

  function redraw() {
    root.querySelector(".plot").replaceChildren(plot());
    drawDescent(false);
  }

  function render() {
    const p = st.p, parts = [];
    if (p.title) parts.push(el("h1", "", p.title));
    if (p.caption) parts.push(el("p", "caption", p.caption));
    parts.push(el("div", "expr num", "y = " + p.expr + (st.g ? `   ·   ${p.compare_label || "y₂"} = ${p.compare_expr}` : "")));
    const fig = el("div", "plot");
    parts.push(fig);
    let host = null;
    if (st.path) {
      host = el("div", "player-host");
      parts.push(host, el("div", "readout num"));
    }
    const sliders = el("div", "sliders");
    p.params.forEach((q, k) => {
      const id = "p" + k;
      const label = el("label", "pname", q.label || q.name);
      label.htmlFor = id;
      const val = el("output", "pval num", num(st.vals[q.name]));
      const input = el("input");
      Object.assign(input, { type: "range", id, min: q.min, max: q.max, step: q.step || (q.max - q.min) / 100, value: st.vals[q.name] });
      input.title = `${num(q.min)} … ${num(q.max)}`;
      input.addEventListener("input", () => {
        st.vals[q.name] = Number(input.value);
        val.textContent = num(st.vals[q.name]);
        if (st.path) { computePath(); player.set(descentCount()); }
        redraw();
      });
      // Thả thanh trượt: bóng tự lăn lại từ đầu.
      input.addEventListener("change", () => { if (player) player.play(); });
      sliders.append(label, input, val);
    });
    parts.push(sliders);
    const links = el("div", "links");
    if (!p.y_range) links.append(link("tự căn lại trục y", () => { const yr = autoY(); if (yr) { st.yr = yr; redraw(); } }));
    links.append(link("hỏi gia sư", () => post({ type: "deeptutor:visualization:prompt",
      text: `Với y = ${p.expr} và ${Object.entries(st.vals).map(([k, v]) => `${k} = ${num(v)}`).join(", ")}, vì sao đồ thị có hình dạng như vậy? Mỗi tham số đang làm gì?` })));
    parts.push(links);
    root.replaceChildren(...parts);
    fig.append(plot());
    if (host) {
      if (player) player.destroy();
      player = window.StepPlayer.mount(host, { count: descentCount(), onStep: (k, o) => { st.dstep = k; drawDescent(o.animate); } });
    }
    resize();
  }

  window.addEventListener("message", (e) => {
    const d = e.data;
    // DeepTutor gói payload thành {format, data} (VisualizationPayload); data mới là JSON của mình.
    const p = d && d.payload;
    if (d && d.type === "deeptutor:visualization:render") load(p && typeof p === "object" && "format" in p && "data" in p ? p.data : p);
  });
  let lastW = 0;
  window.addEventListener("resize", () => {
    if (!st) return;
    if (root.clientWidth !== lastW && root.querySelector(".plot svg")) { lastW = root.clientWidth; redraw(); }
    resize();
  });
})();
