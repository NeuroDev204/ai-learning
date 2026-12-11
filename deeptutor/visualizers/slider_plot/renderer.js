// Renderer slider_plot: y = f(x; tham số) bằng SVG, mỗi tham số một thanh trượt.
// Biểu thức đi qua ExprLogic.compile (không eval). Chữ từ payload gán bằng textContent.
(function () {
  const E = window.ExprLogic;
  const root = document.getElementById("root");
  const SVGNS = "http://www.w3.org/2000/svg";
  const W = 600, H = 340, M = { l: 48, r: 14, t: 12, b: 30 }, SAMPLES = 400;
  let st = null; // {p, f, g, vals, yr}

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
  const resize = () => post({ type: "deeptutor:visualization:resize", height: document.documentElement.scrollHeight });
  const num = (v) => (Math.abs(v) >= 1e4 || (Math.abs(v) < 1e-3 && v !== 0) ? v.toExponential(1) : String(+v.toFixed(3)));
  const isNum = (v) => typeof v === "number" && Number.isFinite(v);

  function showError(msg) {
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
    st = { p, f, g, vals, yr: null };
    st.yr = p.y_range ? p.y_range.slice() : autoY();
    if (!st.yr) return showError("Hàm không có giá trị nào xác định trong khoảng x đã cho.");
    render();
  }

  function pathFor(fn) {
    const [x0, x1] = st.p.x_range, [y0, y1] = st.yr;
    const sx = (x) => M.l + ((x - x0) / (x1 - x0)) * (W - M.l - M.r);
    const sy = (y) => H - M.b - ((y - y0) / (y1 - y0)) * (H - M.t - M.b);
    // Nhấc bút ở NaN và ở cực (xem curve.js); điểm quá xa khung bị kẹp để SVG không nhận số khổng lồ.
    const clampY = (y) => Math.min(y1 + 10 * (y1 - y0), Math.max(y0 - 10 * (y1 - y0), y));
    return window.CurveLogic.curveSegments((x) => fn({ ...st.vals, x }), x0, x1, SAMPLES, st.yr)
      .map((seg) => seg.map(([x, y], i) => (i ? "L" : "M") + sx(x).toFixed(2) + " " + sy(clampY(y)).toFixed(2)).join(""))
      .join("");
  }

  function plot() {
    const [x0, x1] = st.p.x_range, [y0, y1] = st.yr;
    const sx = (x) => M.l + ((x - x0) / (x1 - x0)) * (W - M.l - M.r);
    const sy = (y) => H - M.b - ((y - y0) / (y1 - y0)) * (H - M.t - M.b);
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `Đồ thị y = ${st.p.expr}` });
    const clip = svg("clipPath", { id: "area" });
    clip.append(svg("rect", { x: M.l, y: M.t, width: W - M.l - M.r, height: H - M.t - M.b }));
    s.append(clip);
    for (const t of niceTicks(x0, x1)) {
      s.append(svg("line", { x1: sx(t), x2: sx(t), y1: M.t, y2: H - M.b, class: "grid" }));
      const lab = svg("text", { x: sx(t), y: H - M.b + 16, class: "tick", "text-anchor": "middle" });
      lab.textContent = num(t); s.append(lab);
    }
    for (const t of niceTicks(y0, y1)) {
      s.append(svg("line", { x1: M.l, x2: W - M.r, y1: sy(t), y2: sy(t), class: "grid" }));
      const lab = svg("text", { x: M.l - 6, y: sy(t) + 4, class: "tick", "text-anchor": "end" });
      lab.textContent = num(t); s.append(lab);
    }
    if (x0 < 0 && x1 > 0) s.append(svg("line", { x1: sx(0), x2: sx(0), y1: M.t, y2: H - M.b, class: "axis" }));
    if (y0 < 0 && y1 > 0) s.append(svg("line", { x1: M.l, x2: W - M.r, y1: sy(0), y2: sy(0), class: "axis" }));
    if (st.g) s.append(svg("path", { d: pathFor(st.g), class: "curve cmp", "clip-path": "url(#area)" }));
    s.append(svg("path", { d: pathFor(st.f), class: "curve main", "clip-path": "url(#area)" }));
    return s;
  }

  function subst(expr) {
    return Object.entries(st.vals).map(([k, v]) => `${k} = ${num(v)}`).join(", ");
  }

  function render() {
    const p = st.p, parts = [];
    if (p.title) parts.push(el("h1", "", p.title));
    parts.push(el("p", "caption", p.caption || ""));
    const fig = el("div", "plot");
    fig.append(plot());
    parts.push(fig);
    const legend = el("div", "legend");
    legend.append(el("span", "sw main-sw"), el("span", "", "y = " + p.expr));
    if (st.g) legend.append(el("span", "sw cmp-sw"), el("span", "", (p.compare_label ? p.compare_label + ": " : "") + p.compare_expr));
    parts.push(legend);
    const sliders = el("div", "sliders");
    p.params.forEach((q, k) => {
      const row = el("div", "slider");
      const id = "p" + k;
      const label = el("label", "", "");
      label.htmlFor = id;
      const name = el("span", "pname", (q.label || q.name) + " ");
      const val = el("output", "pval", num(st.vals[q.name]));
      label.append(name, val);
      const input = el("input");
      Object.assign(input, { type: "range", id, min: q.min, max: q.max, step: q.step || (q.max - q.min) / 100, value: st.vals[q.name] });
      input.addEventListener("input", () => {
        st.vals[q.name] = Number(input.value);
        val.textContent = num(st.vals[q.name]);
        fig.replaceChildren(plot());
        now.textContent = "Đang xem: " + subst();
      });
      row.append(label, input, el("span", "range", `${num(q.min)} … ${num(q.max)}`));
      sliders.append(row);
    });
    parts.push(sliders);
    const now = el("div", "now", "Đang xem: " + subst());
    parts.push(now);
    const actions = el("div", "actions");
    if (!p.y_range) {
      const fit = el("button", "btn ghost", "Tự căn lại trục y");
      fit.type = "button";
      fit.addEventListener("click", () => { const yr = autoY(); if (yr) { st.yr = yr; fig.replaceChildren(plot()); } });
      actions.append(fit);
    }
    const ask = el("button", "btn ghost", "Hỏi gia sư về hình này");
    ask.type = "button";
    ask.addEventListener("click", () => post({ type: "deeptutor:visualization:prompt",
      text: `Với y = ${p.expr} và ${subst()}, vì sao đồ thị có hình dạng như vậy? Mỗi tham số đang làm gì?` }));
    actions.append(ask);
    parts.push(actions);
    root.replaceChildren(...parts);
    resize();
  }

  window.addEventListener("message", (e) => {
    const d = e.data;
    // DeepTutor gói payload thành {format, data} (VisualizationPayload); data mới là JSON của mình.
    const p = d && d.payload;
    if (d && d.type === "deeptutor:visualization:render") load(p && typeof p === "object" && "format" in p && "data" in p ? p.data : p);
  });
  window.addEventListener("resize", () => st && resize());
})();
