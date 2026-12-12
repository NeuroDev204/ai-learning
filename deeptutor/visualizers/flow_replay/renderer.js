// Renderer flow_replay: luồng SVG sáng dần từng nút theo bước (StepPlayer), tự chạy một lần khi cuộn tới.
// SVG do FlowLogic.toSvg dựng (chữ đã escape), parse bằng DOMParser; chữ khác gán bằng textContent, không innerHTML.
(function () {
  const F = window.FlowLogic;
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
    try { model = F.normalize(p); } catch (e) { return showError(e.message); }
    cleanup();

    const lay = F.layout(model);
    const parts = [];
    if (model.title) parts.push(el("h1", "", model.title));
    if (model.caption) parts.push(el("p", "caption", model.caption));
    const fig = el("div", "flow");
    const note = el("p", "note");
    const host = el("div");
    parts.push(fig, note, host);
    root.replaceChildren(...parts);

    let prev = 0, bad = false;
    const draw = (k, animate) => {
      const fr = F.frame(model, k);
      const doc = new DOMParser().parseFromString(F.toSvg(model, lay, fr, {}), "image/svg+xml");
      // Lỗi XML còn sót (flow.js đã bỏ ký tự cấm) thì báo lỗi, không để hình trắng.
      if (doc.querySelector("parsererror") || doc.documentElement.localName !== "svg") { bad = true; return showError("SVG không hợp lệ"); }
      const svg = document.importNode(doc.documentElement, true);
      if (animate && k > prev) {
        const before = F.frame(model, prev);
        svg.querySelectorAll("[data-node]").forEach((g) => { if (fr.fresh.has(g.dataset.node)) g.classList.add("anim-in"); });
        svg.querySelectorAll("[data-edge]").forEach((path) => {
          if (!fr.edges.has(+path.dataset.edge) || before.edges.has(+path.dataset.edge)) return;
          path.setAttribute("pathLength", "1");
          path.classList.add("anim-in");
        });
      }
      prev = k;
      if (svg.style) { svg.style.width = "100%"; svg.style.maxWidth = Math.round(lay.width * 1.35) + "px"; }  // hình nhỏ được phóng to vừa thẻ
      fig.replaceChildren(svg);
      note.textContent = fr.note;
      resize();
    };
    player = window.StepPlayer.mount(host, { count: model.steps.length, intervalMs: 2200, onStep: (k, o) => draw(k, o.animate) });
    if (bad) return;
    resize();

    // Hình vào khung nhìn lần đầu: hiện bước 1 ngay rồi tự chạy tiếp (một lần). Giảm chuyển động: nhảy tới bước cuối.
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
