// Renderer tensor_explorer: nhận payload từ DeepTutor qua postMessage, vẽ lưới tensor + hàng bộ nhớ.
// Sau reshape/transpose, các ô bay từ chỗ cũ sang chỗ mới theo từng bước (StepPlayer).
// Mọi chữ từ payload gán bằng textContent (không innerHTML).
(function () {
  const T = window.TensorLogic;
  const root = document.getElementById("root");
  let st = null; // {title, caption, memory, original, baseShape, view:{shape,strides}, sel, note, form, anim}
  let player = null;

  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  };
  const fmt = (a) => "[" + a.join(", ") + "]";
  const post = (msg) => window.parent.postMessage(msg, "*");
  // Gửi ngay (đọc scrollHeight tự tính layout); rAF có thể không chạy khi iframe sandbox chưa hiện trên màn hình.
  // Báo chiều cao nội dung, không dùng scrollHeight: nó ≥ chiều cao iframe nên host (cao = báo + 8px) phình mãi.
  const resize = () => post({ type: "deeptutor:visualization:resize", height: document.body.offsetHeight });
  const isContiguous = (v) => T.isContiguous(v.shape, v.strides);

  function parseList(text) {
    const parts = String(text).replace(/[()[\]\s]/g, "").split(",").filter((s) => s !== "");
    const nums = parts.map(Number);
    return nums.length && nums.every(Number.isInteger) ? nums : null;
  }

  // Giá trị theo thứ tự C-order của view hiện tại (dùng khi reshape một view không liên tục => phải copy).
  function materialize(view, memory) {
    return T.readingOrder(view.shape, view.strides).map((o) => memory[o]);
  }

  // Dãy số có màu theo chiều: "2×3×4" hoặc "(12, 4, 1)".
  function colored(nums, sep, open = "", close = "") {
    const span = el("span", "num");
    const cls = T.axisClasses(nums.length);
    span.append(open);
    nums.forEach((n, k) => {
      if (k) span.append(sep);
      span.append(el("span", cls[k], String(n)));
    });
    span.append(close);
    return span;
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
    stopAnim();
    st = { title: p.title || "", caption: p.caption || "", memory, original: memory.slice(), baseShape: p.shape.slice(),
      view: { shape: p.shape.slice(), strides: T.strides(p.shape) }, sel, note, form: null, anim: null };
    render();
  }

  function showError(msg) {
    stopAnim();
    root.replaceChildren(el("div", "error", "Không vẽ được hình: " + msg));
    resize();
  }

  const selectedOffset = () => (st.sel ? T.offset(st.sel, st.view.strides) : -1);

  // ghost = bản mờ của bố cục cũ (chỗ các ô bay đi), không bấm được.
  function cell(idx, view, memory, ghost) {
    const off = T.offset(idx, view.strides);
    if (ghost) {
      const g = el("div", "cell ghost", T.formatValue(memory[off]));
      g.dataset.off = String(off);
      return g;
    }
    const slot = el("span", "slot");
    const b = el("button", "cell", T.formatValue(memory[off]));
    b.type = "button";
    b.dataset.off = String(off);
    b.setAttribute("aria-label", `phần tử ${fmt(idx)} = ${memory[off]}`);
    if (st.sel && fmt(st.sel) === fmt(idx)) { b.classList.add("sel"); b.setAttribute("aria-pressed", "true"); }
    b.addEventListener("click", () => { st.sel = idx; st.note = ""; render(); });
    slot.append(b);
    return slot;
  }

  function grid2d(prefix, view, memory, ghost) {
    const shape = view.shape, nd = shape.length;
    const rows = nd >= 2 ? shape[nd - 2] : 1, cols = shape[nd - 1];
    const g = el("div", "grid");
    g.style.gridTemplateColumns = `repeat(${cols}, minmax(var(--cell), max-content))`;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) g.append(cell(nd >= 2 ? [...prefix, r, c] : [c], view, memory, ghost));
    return g;
  }

  // Các chiều đầu (ngoài 2 chiều cuối) thành các "lát" đặt cạnh nhau, có nhãn kiểu NumPy.
  function blocks(view = st.view, memory = st.memory, ghost = false) {
    const shape = view.shape, lead = shape.slice(0, Math.max(0, shape.length - 2));
    const cls = T.axisClasses(shape.length);
    const wrap = el("div", "blocks" + (ghost ? " before" : st.anim ? " after" : ""));
    const n = T.product(lead);
    for (let f = 0; f < n; f++) {
      const prefix = lead.length ? T.unravel(f, lead) : [];
      const box = el("div", "block");
      if (lead.length) {
        const label = el("div", "block-label");
        label.append("[");
        prefix.forEach((i, k) => { label.append(el("span", cls[k], String(i)), ", "); });
        label.append(shape.length >= 2 ? ":, :]" : ":]");
        box.append(label);
      }
      box.append(grid2d(prefix, view, memory, ghost));
      wrap.append(box);
    }
    return wrap;
  }

  function memoryRow() {
    const row = el("div", "memory");
    row.setAttribute("aria-label", "bộ nhớ: dãy phẳng");
    st.memory.forEach((v, o) => {
      const m = el("div", "mem" + (o === selectedOffset() ? " hit" : ""), T.formatValue(v));
      m.dataset.off = String(o);
      m.title = `vị trí ${o}`;
      m.setAttribute("aria-label", `bộ nhớ vị trí ${o} = ${v}`);
      row.append(m);
    });
    row.append(el("span", "mem-label", "← bộ nhớ"));
    return row;
  }

  function formula() {
    const v = st.view;
    if (!st.sel) return el("div", "formula muted", "Bấm một ô.");
    const box = el("div", "formula num");
    const cls = T.axisClasses(v.shape.length);
    st.sel.forEach((i, k) => {
      if (k) box.append(" + ");
      box.append(el("span", cls[k], String(i)), `×${v.strides[k]}`);
    });
    const off = selectedOffset();
    box.append(" = ", el("b", "c-chg", String(off)));
    if (st.memory[off] !== off) box.append(el("span", "muted", ` · giá trị ${T.formatValue(st.memory[off])}`));
    return box;
  }

  function link(text, onClick, extra = "") {
    const b = el("button", "link" + extra, text);
    b.type = "button";
    b.addEventListener("click", onClick);
    return b;
  }

  function form() {
    if (!st.form) return null;
    const isReshape = st.form === "reshape";
    const wrap = el("div", "form");
    const input = el("input");
    input.id = "op-input";
    input.inputMode = "numeric";
    input.placeholder = isReshape ? "vd 6, 4" : "trống = đảo ngược";
    input.setAttribute("aria-label", isReshape ? "shape mới" : "thứ tự chiều");
    const go = () => (isReshape ? doReshape : doTranspose)(input.value);
    const b = el("button", "apply", "Áp dụng");
    b.type = "button";
    b.addEventListener("click", go);
    input.addEventListener("keydown", (e) => { if (e.key === "Enter") go(); });
    wrap.append(input, b);
    return wrap;
  }

  // ---- Chuyển động ----
  // Vị trí mỗi ô theo "danh tính" phần tử (offset bộ nhớ trước thao tác), tính tương đối với root.
  function positions(selector) {
    const base = root.getBoundingClientRect();
    const out = new Map();
    root.querySelectorAll(selector).forEach((c) => {
      const r = c.getBoundingClientRect();
      out.set(Number(c.dataset.off), { x: r.left - base.left, y: r.top - base.top });
    });
    return out;
  }

  function stopAnim() {
    if (player) { player.destroy(); player = null; }
    if (st) st.anim = null;
  }

  // Ghi vị trí cũ, đổi view bằng `change()`, rồi dựng player.
  function animate(change) {
    stopAnim();
    st.form = null;
    const oldMemory = st.memory.slice();
    const before = { shape: st.view.shape.slice(), strides: st.view.strides.slice() };
    const copied = change();
    // src[o mới] = offset cũ của phần tử đó; copy thì bộ nhớ đã sắp lại theo thứ tự đọc cũ.
    const oldOrder = T.readingOrder(before.shape, before.strides);
    const src = (o) => (copied ? oldOrder[o] : o);
    const order = T.readingOrder(st.view.shape, st.view.strides);
    const groups = T.animSteps(order, st.view.shape[st.view.shape.length - 1]);
    st.anim = { before, oldMemory, copied, src, groups, step: 0, count: groups.length + (copied ? 1 : 0) };
    render();
    player.play();
  }

  function applyStep(step, animateMove) {
    const a = st.anim;
    if (!a) return;
    a.step = step;
    const moved = Math.min(step, a.groups.length);
    const done = new Set(a.groups.slice(0, moved).flat());
    const current = new Set(step >= 1 && step <= a.groups.length ? a.groups[step - 1] : []);
    root.querySelectorAll(".after .cell").forEach((c) => {
      const o = Number(c.dataset.off);
      const from = a.oldPos.get(a.src(o)), to = a.newPos.get(o);
      c.style.transition = animateMove ? "transform .45s ease" : "none";
      c.style.transform = done.has(o) || !from || !to ? "" : `translate(${from.x - to.x}px, ${from.y - to.y}px)`;
      c.classList.toggle("moving", current.has(o));
    });
    // Trước bước copy, hàng bộ nhớ vẫn là bộ nhớ cũ; ô cam là chỗ của phần tử đang bay.
    const showOld = a.copied && step <= a.groups.length;
    const gone = new Set([...done].map(a.src));
    root.querySelectorAll(".before .cell").forEach((g) => g.classList.toggle("gone", gone.has(Number(g.dataset.off))));
    const mem = root.querySelector(".memory");
    if (mem) {
      const hits = new Set([...current].map((o) => (showOld ? a.src(o) : o)));
      mem.querySelectorAll(".mem").forEach((m) => {
        const o = Number(m.dataset.off);
        m.textContent = T.formatValue((showOld ? a.oldMemory : st.memory)[o]);
        m.classList.toggle("hit", hits.size ? hits.has(o) : o === selectedOffset());
      });
    }
  }

  function doReshape(text) {
    const ns = parseList(text);
    if (!ns) { st.note = "Nhập shape mới dạng 6, 4"; return render(); }
    if (!T.canReshape(st.view.shape, ns)) {
      const e = T.validateShape(ns);
      st.note = e || `Không reshape được: ${fmt(st.view.shape)} có ${T.product(st.view.shape)} phần tử, ${fmt(ns)} có ${T.product(ns)}.`;
      return render();
    }
    st.sel = null;
    animate(() => {
      const copy = !isContiguous(st.view);
      if (copy) {
        st.memory = materialize(st.view, st.memory);
        st.note = "Tensor đang không liên tục nên reshape phải copy: bước cuối sắp lại bộ nhớ.";
      } else st.note = "Reshape giữ nguyên bộ nhớ: ô cam chạy đều từ trái sang phải.";
      st.view = { shape: ns, strides: T.strides(ns) };
      return copy;
    });
  }

  function doTranspose(text) {
    const nd = st.view.shape.length;
    const perm = text.trim() ? parseList(text) : [...Array(nd).keys()].reverse();
    let next;
    try { next = T.transpose(st.view.shape, st.view.strides, perm || []); }
    catch (e) { st.note = e.message; return render(); }
    st.sel = null;
    animate(() => {
      st.view = next;
      st.note = `Transpose ${fmt(perm)}: chỉ đổi strides, bộ nhớ giữ nguyên, nên ô cam nhảy cách quãng.`;
      return false;
    });
  }

  function reset() {
    stopAnim();
    st.memory = st.original.slice();
    st.view = { shape: st.baseShape.slice(), strides: T.strides(st.baseShape) };
    st.sel = null; st.note = ""; st.form = null;
    render();
  }

  function render() {
    const v = st.view;
    const head = el("div", "head");
    // Shape trong tiêu đề tô màu theo chiều; nếu tiêu đề đã ghi shape (vd "Tensor 2×3×4") thì tô ngay chỗ đó.
    // Tiêu đề do gia sư viết thường ghi shape ban đầu: thay chỗ đó bằng shape hiện tại.
    const title = st.title || "Tensor", plain = st.baseShape.join("×"), at = title.indexOf(plain);
    const h1 = el("h1");
    if (at >= 0) h1.append(title.slice(0, at), colored(v.shape, "×"), title.slice(at + plain.length));
    else h1.append(title + " ", colored(v.shape, "×"));
    head.append(h1);
    const meta = el("div", "meta");
    meta.append("strides ", colored(v.strides, ", ", "(", ")"));
    if (!isContiguous(v)) meta.append(" · view không liên tục");
    head.append(meta);
    if (st.caption) head.append(el("p", "caption", st.caption));

    const parts = [head];
    const host = el("div", "player-host");
    parts.push(host);
    if (st.anim) {
      parts.push(el("div", "phase", "trước"), blocks(st.anim.before, st.anim.oldMemory, true), el("div", "phase", "sau"));
    }
    parts.push(blocks(), memoryRow(), formula());
    if (st.note) parts.push(el("div", "note", st.note));
    const links = el("div", "links");
    const toggle = (name) => () => { st.form = st.form === name ? null : name; render(); const i = root.querySelector("#op-input"); if (i) i.focus(); };
    links.append(link("reshape", toggle("reshape"), st.form === "reshape" ? " on" : ""),
      link("transpose", toggle("transpose"), st.form === "transpose" ? " on" : ""),
      link("về ban đầu", reset));
    if (st.sel) links.append(link("hỏi gia sư", () => post({ type: "deeptutor:visualization:prompt",
      text: `Vì sao ô ${fmt(st.sel)} của tensor shape ${fmt(v.shape)} với strides ${fmt(v.strides)} lại nằm ở vị trí ${selectedOffset()} trong bộ nhớ?` })));
    parts.push(links);
    const f = form();
    if (f) parts.push(f);
    root.replaceChildren(...parts);

    if (st.anim) {
      // Đo vị trí nghỉ của từng ô một lần mỗi lần vẽ (lúc chưa có transform), rồi các bước chỉ ghi transform.
      st.anim.oldPos = positions(".before .cell");
      st.anim.newPos = positions(".after .cell");
      if (!player) player = window.StepPlayer.mount(host, { count: st.anim.count, onStep: (k, o) => applyStep(k, o.animate) });
      else { host.append(player.el); applyStep(st.anim.step, false); }
    }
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
