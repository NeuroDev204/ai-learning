// Renderer tensor_explorer: nhận payload từ DeepTutor qua postMessage, vẽ lưới tensor + hàng bộ nhớ.
// Mọi chữ từ payload gán bằng textContent (không innerHTML).
(function () {
  const T = window.TensorLogic;
  const root = document.getElementById("root");
  let st = null; // {title, caption, memory, base:{shape}, view:{shape,strides}, sel, note}

  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  };
  const fmt = (a) => "[" + a.join(", ") + "]";
  const post = (msg) => window.parent.postMessage(msg, "*");
  // Gửi ngay (đọc scrollHeight tự tính layout); rAF có thể không chạy khi iframe sandbox chưa hiện trên màn hình.
  const resize = () => post({ type: "deeptutor:visualization:resize", height: document.documentElement.scrollHeight });
  const isContiguous = (v) => T.isContiguous(v.shape, v.strides);

  function parseList(text) {
    const parts = String(text).replace(/[()[\]\s]/g, "").split(",").filter((s) => s !== "");
    const nums = parts.map(Number);
    return nums.length && nums.every(Number.isInteger) ? nums : null;
  }

  // Giá trị theo thứ tự C-order của view hiện tại (dùng khi reshape một view không liên tục => phải copy).
  function materialize(view, memory) {
    const n = T.product(view.shape);
    const out = [];
    for (let f = 0; f < n; f++) out.push(memory[T.offset(T.unravel(f, view.shape), view.strides)]);
    return out;
  }

  function load(payload) {
    let p = payload;
    if (typeof p === "string") {
      try { p = JSON.parse(p); } catch { return showError("Dữ liệu gửi tới hình không phải JSON hợp lệ."); }
    }
    if (!p || typeof p !== "object") return showError("Thiếu dữ liệu cho hình.");
    const err = T.validateShape(p.shape);
    if (err) return showError(err);
    const n = T.product(p.shape);
    let memory = Array.from({ length: n }, (_, i) => i);
    if (p.values !== undefined) {
      if (!Array.isArray(p.values) || p.values.length !== n || !p.values.every((v) => typeof v === "number" && Number.isFinite(v)))
        return showError(`"values" phải có đúng ${n} số (tích các chiều của shape ${fmt(p.shape)}).`);
      memory = p.values.slice();
    }
    let sel = null, note = "";
    if (p.highlight !== undefined) {
      const ok = Array.isArray(p.highlight) && p.highlight.length === p.shape.length && p.highlight.every((i, k) => Number.isInteger(i) && i >= 0 && i < p.shape[k]);
      if (ok) sel = p.highlight.slice();
      else note = "Bỏ qua ô chọn sẵn vì chỉ số không khớp shape.";
    }
    st = { title: p.title || "", caption: p.caption || "", memory, original: memory.slice(), baseShape: p.shape.slice(),
      view: { shape: p.shape.slice(), strides: T.strides(p.shape) }, sel, note };
    render();
  }

  function showError(msg) {
    root.replaceChildren(el("div", "error", "Không vẽ được hình: " + msg));
    resize();
  }

  function selectedOffset() {
    return st.sel ? T.offset(st.sel, st.view.strides) : -1;
  }

  function cell(idx) {
    const off = T.offset(idx, st.view.strides);
    const b = el("button", "cell", T.formatValue(st.memory[off]));
    b.type = "button";
    b.setAttribute("aria-label", `phần tử ${fmt(idx)} = ${st.memory[off]}`);
    if (st.sel && fmt(st.sel) === fmt(idx)) { b.classList.add("sel"); b.setAttribute("aria-pressed", "true"); }
    b.addEventListener("click", () => { st.sel = idx; st.note = ""; render(); });
    return b;
  }

  function grid2d(prefix) {
    const shape = st.view.shape, nd = shape.length;
    const rows = nd >= 2 ? shape[nd - 2] : 1, cols = shape[nd - 1];
    const g = el("div", "grid");
    g.style.gridTemplateColumns = `repeat(${cols}, minmax(var(--cell), max-content))`;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) g.append(cell(nd >= 2 ? [...prefix, r, c] : [c]));
    return g;
  }

  // Các chiều đầu (ngoài 2 chiều cuối) thành các "lát" đặt cạnh nhau, có nhãn kiểu NumPy.
  function blocks() {
    const shape = st.view.shape, lead = shape.slice(0, Math.max(0, shape.length - 2));
    const wrap = el("div", "blocks");
    const n = T.product(lead);
    for (let f = 0; f < n; f++) {
      const prefix = lead.length ? T.unravel(f, lead) : [];
      const box = el("div", "block");
      if (lead.length) box.append(el("div", "block-label", fmt([...prefix, ...(shape.length >= 2 ? [":", ":"] : [":"])])));
      box.append(grid2d(prefix));
      wrap.append(box);
    }
    return wrap;
  }

  function memoryRow() {
    const row = el("div", "memory");
    const so = selectedOffset();
    st.memory.forEach((v, o) => {
      const m = el("div", "mem" + (o === so ? " hit" : ""));
      m.append(el("span", "mem-v", T.formatValue(v)), el("span", "mem-o", String(o)));
      m.setAttribute("aria-label", `bộ nhớ vị trí ${o} = ${v}`);
      row.append(m);
    });
    return row;
  }

  function info() {
    const box = el("div", "info");
    const v = st.view;
    box.append(el("div", "", `shape ${fmt(v.shape)} · strides (bước nhảy trong bộ nhớ) ${fmt(v.strides)} · ` +
      (isContiguous(v) ? "liên tục (contiguous)" : "không liên tục: đây là view, bộ nhớ chưa bị sắp lại")));
    if (st.sel) {
      const terms = st.sel.map((i, k) => `${i}×${v.strides[k]}`).join(" + ");
      box.append(el("div", "formula", `Ô ${fmt(st.sel)} → offset = ${terms} = ${selectedOffset()} → giá trị ${T.formatValue(st.memory[selectedOffset()])}`));
    } else box.append(el("div", "muted", "Bấm một ô để xem nó nằm ở đâu trong bộ nhớ."));
    if (st.note) box.append(el("div", "note", st.note));
    return box;
  }

  function control(labelText, placeholder, buttonText, onApply) {
    const wrap = el("div", "control");
    const id = "in-" + buttonText.replace(/\W+/g, "");
    const label = el("label", "", labelText);
    label.htmlFor = id;
    const input = el("input");
    input.id = id; input.placeholder = placeholder; input.inputMode = "numeric";
    const b = el("button", "btn", buttonText);
    b.type = "button";
    const go = () => onApply(input.value);
    b.addEventListener("click", go);
    input.addEventListener("keydown", (e) => { if (e.key === "Enter") go(); });
    wrap.append(label, input, b);
    return wrap;
  }

  function doReshape(text) {
    const ns = parseList(text);
    if (!ns) { st.note = "Nhập shape mới dạng 6,4"; return render(); }
    if (!T.canReshape(st.view.shape, ns)) {
      const e = T.validateShape(ns);
      st.note = e || `Không reshape được: ${fmt(st.view.shape)} có ${T.product(st.view.shape)} phần tử, ${fmt(ns)} có ${T.product(ns)}.`;
      return render();
    }
    if (isContiguous(st.view)) st.note = `Reshape thành ${fmt(ns)}: bộ nhớ giữ nguyên, chỉ đổi shape và strides (view).`;
    else { st.memory = materialize(st.view, st.memory); st.note = `Reshape thành ${fmt(ns)}: tensor đang không liên tục nên ở đây copy và sắp lại bộ nhớ theo thứ tự mới (NumPy copy khi không giữ được view; PyTorch .view() sẽ báo lỗi, cần .reshape()).`; }
    st.view = { shape: ns, strides: T.strides(ns) };
    st.sel = null;
    render();
  }

  function doTranspose(text) {
    const nd = st.view.shape.length;
    const perm = text.trim() ? parseList(text) : [...Array(nd).keys()].reverse();
    try { st.view = T.transpose(st.view.shape, st.view.strides, perm || []); }
    catch (e) { st.note = e.message; return render(); }
    st.sel = null;
    st.note = `Transpose ${fmt(perm)}: shape và strides đổi chỗ theo nhau, bộ nhớ không đổi.`;
    render();
  }

  function render() {
    const parts = [];
    if (st.title) parts.push(el("h1", "", st.title));
    if (st.caption) parts.push(el("p", "caption", st.caption));
    parts.push(el("h2", "", "Tensor (nhìn theo shape)"), blocks());
    parts.push(el("h2", "", "Bộ nhớ (memory): dãy phẳng, số nhỏ là vị trí (offset)"), memoryRow());
    parts.push(info());
    const controls = el("div", "controls");
    controls.append(
      control("Reshape thành", "ví dụ 6,4", "Reshape", doReshape),
      control("Transpose thứ tự chiều", "trống = đảo ngược", "Transpose", doTranspose),
    );
    const reset = el("button", "btn ghost", "Về ban đầu");
    reset.type = "button";
    reset.addEventListener("click", () => {
      st.memory = st.original.slice(); st.view = { shape: st.baseShape.slice(), strides: T.strides(st.baseShape) }; st.sel = null; st.note = ""; render();
    });
    const ask = el("button", "btn ghost", "Hỏi gia sư về ô này");
    ask.type = "button";
    ask.disabled = !st.sel;
    ask.addEventListener("click", () => post({ type: "deeptutor:visualization:prompt",
      text: `Vì sao ô ${fmt(st.sel)} của tensor shape ${fmt(st.view.shape)} với strides ${fmt(st.view.strides)} lại nằm ở vị trí ${selectedOffset()} trong bộ nhớ?` }));
    controls.append(reset, ask);
    parts.push(controls);
    const legend = el("div", "legend");
    legend.append(el("span", "sw sel-sw"), el("span", "", "ô đang chọn"), el("span", "sw hit-sw"), el("span", "", "vị trí của nó trong bộ nhớ"));
    parts.push(legend);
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
