// Renderer array_replay: mảng vẽ thành các cột; con trỏ (i, j…) chạy dưới cột, cột trượt sang ô mới khi hoán đổi.
// Dựng DOM một lần, mỗi bước chỉ đổi transform/chiều cao/class nên CSS transition tạo chuyển động. Chữ gán bằng textContent.
(function () {
  const A = window.ArrayLogic;
  const root = document.getElementById("root");
  let player = null, observer = null;

  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  };
  const post = (msg) => window.parent.postMessage(msg, "*");
  // Báo chiều cao nội dung, không dùng scrollHeight: nó ≥ chiều cao iframe nên host (cao = báo + 8px) phình mãi.
  const resize = () => post({ type: "deeptutor:visualization:resize", height: document.body.offsetHeight });
  const fmt = (v) => String(Math.round(v * 1000) / 1000);

  function cleanup() {
    if (player) { player.destroy(); player = null; }
    if (observer) { observer.disconnect(); observer = null; }
  }
  function showError(msg) {
    cleanup();
    root.replaceChildren(el("div", "error", "Không vẽ được hình: " + msg));
    resize();
  }

  function load(payload) {
    let p = payload;
    if (typeof p === "string") {
      try { p = JSON.parse(p); } catch { return showError("Dữ liệu gửi tới hình không phải JSON hợp lệ."); }
    }
    let model;
    try { model = A.normalize(p); } catch (e) { return showError(e.message); }
    cleanup();

    const n = model.array.length, w = 100 / n, BAR = 190, ROW = 22;
    const PTR_COLORS = ["var(--c-chg)", "var(--c-seq)", "var(--c-head)", "var(--c-d)"];
    const height = A.heights(model);
    const names = [...new Set(model.steps.flatMap((s) => Object.keys(s.pointers)))];
    const parts = [];
    if (model.title) parts.push(el("h1", "", model.title));
    if (model.caption) parts.push(el("p", "caption", model.caption));
    const wrap = el("div", "arr"), stage = el("div", "stage"), slots = el("div", "slots"), ptrs = el("div", "ptrs");
    const cols = model.array.map(() => {
      const c = el("div", "col");
      c.style.width = w + "%";
      c.append(el("span", "val"), el("div", "bar"));
      stage.appendChild(c);
      return c;
    });
    model.array.forEach((_, i) => slots.appendChild(el("span", "", String(i))));
    let marks_i = 0;
    const marks = names.map((name) => {
      const m = el("div", "ptr off", "▲ " + name);
      m.style.width = w + "%";
      m.style.color = PTR_COLORS[marks_i++ % PTR_COLORS.length];
      ptrs.appendChild(m);
      return m;
    });
    ptrs.style.height = Math.max(1, names.length) * ROW + "px";
    wrap.append(stage, slots, ptrs);
    const note = el("p", "note");
    const host = el("div");
    parts.push(wrap, note, host);
    root.replaceChildren(...parts);

    const draw = (k) => {
      const fr = A.frame(model, k);
      fr.items.forEach((it) => {
        const c = cols[it.id];
        c.style.transform = `translateX(${it.slot * 100}%)`;
        c.className = "col" + (fr.done.has(it.slot) ? " done" : "") + (fr.compare.has(it.slot) ? " cmp" : "") + (fr.changed.has(it.slot) ? " chg" : "");
        // Gắn lại class swp sau một lần reflow để hiệu ứng nhấc cột chạy lại cả khi hai bước liền nhau cùng đổi chỗ.
        if (fr.swapped.has(it.slot)) { void c.offsetWidth; c.classList.add("swp"); }
        c.firstChild.textContent = fmt(it.value);
        c.lastChild.style.height = Math.round(height(it.value) * BAR) + "px";
      });
      // Nhiều con trỏ cùng một ô thì xếp chồng xuống dưới, không đè nhau.
      const used = {};
      names.forEach((name, i) => {
        const slot = fr.pointers[name], m = marks[i];
        if (slot == null) { m.classList.add("off"); return; }
        const row = used[slot] = (used[slot] || 0) + 1;
        m.classList.remove("off");
        m.style.transform = `translate(${slot * 100}%, ${(row - 1) * ROW}px)`;
      });
      note.textContent = fr.note;
      resize();
    };
    player = window.StepPlayer.mount(host, { count: model.steps.length, intervalMs: 1300, onStep: (k) => draw(k) });
    resize();

    // Hình vào khung nhìn lần đầu: tự chạy một lần. Giảm chuyển động: nhảy tới bước cuối.
    const reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const count = model.steps.length;
    const run = () => {
      if (reduced) return player.goto(count);
      player.goto(1);
      if (count > 1) player.play();
    };
    if (typeof IntersectionObserver === "function") {
      observer = new IntersectionObserver((entries) => {
        if (!entries.some((e) => e.isIntersecting)) return;
        observer.disconnect();
        observer = null;
        run();
      }, { threshold: 0.5 });
      observer.observe(root);
    } else run();
  }

  window.addEventListener("message", (e) => {
    const d = e.data;
    // DeepTutor gói payload thành {format, data} (VisualizationPayload); data mới là JSON của mình.
    const p = d && d.payload;
    if (d && d.type === "deeptutor:visualization:render") load(p && typeof p === "object" && "format" in p && "data" in p ? p.data : p);
  });
  window.addEventListener("resize", () => { if (player) resize(); });
})();
