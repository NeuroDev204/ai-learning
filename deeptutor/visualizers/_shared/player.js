// Bộ điều khiển từng bước ⏮ ◀ ⏯ ▶ dùng chung (globalThis.StepPlayer; node: module.exports).
// Bước 0 = trạng thái ban đầu, bước count = xong.
(function (root) {
  const clamp = (k, n) => Math.max(0, Math.min(n, k));

  function reduce(s, a) {
    switch (a.type) {
      case "first": return { ...s, step: 0, playing: false };
      case "prev": return { ...s, step: clamp(s.step - 1, s.count), playing: false };
      case "next": return { ...s, step: clamp(s.step + 1, s.count), playing: false };
      case "goto": return { ...s, step: clamp(a.step, s.count), playing: false };
      case "toggle":
        if (s.playing) return { ...s, playing: false };
        return { ...s, step: s.step >= s.count ? 0 : s.step, playing: s.count > 0 };
      case "tick": {
        const step = clamp(s.step + 1, s.count);
        return { ...s, step, playing: s.playing && step < s.count };
      }
      default: return s;
    }
  }

  // Tự chạy hết ~10 s, mỗi bước 150–800 ms.
  const intervalFor = (count) => Math.max(150, Math.min(800, Math.floor(10000 / Math.max(1, count))));

  function mount(container, opts) {
    const doc = container.ownerDocument;
    const reduced = !!(root.matchMedia && root.matchMedia("(prefers-reduced-motion: reduce)").matches);
    let state = { step: 0, count: opts.count, playing: false };
    let timer = null;

    const el = doc.createElement("div");
    el.className = "player";
    el.tabIndex = 0;
    el.setAttribute("role", "group");
    el.setAttribute("aria-label", "Chạy từng bước");
    const btn = (text, label, type) => {
      const b = doc.createElement("button");
      b.type = "button";
      b.textContent = text;
      b.setAttribute("aria-label", label);
      b.addEventListener("click", () => dispatch({ type }));
      el.appendChild(b);
      return b;
    };
    btn("⏮", "Về đầu", "first");
    btn("◀", "Lùi một bước", "prev");
    const play = btn("⏯", "Chạy hoặc dừng", "toggle");
    btn("▶", "Tới một bước", "next");
    const bar = doc.createElement("div");
    bar.className = "player-bar";
    const fill = doc.createElement("span");
    bar.appendChild(fill);
    el.appendChild(bar);
    const label = doc.createElement("span");
    label.className = "player-label";
    el.appendChild(label);

    el.addEventListener("keydown", (e) => {
      const type = { ArrowLeft: "prev", ArrowRight: "next", " ": "toggle" }[e.key];
      if (!type) return;
      e.preventDefault();
      dispatch({ type });
    });

    const interval = () => opts.intervalMs || intervalFor(state.count);
    function syncTimer() {
      if (state.playing && !timer) timer = setInterval(() => dispatch({ type: "tick" }), interval());
      if (!state.playing && timer) { clearInterval(timer); timer = null; }
    }
    function paint() {
      fill.style.width = (state.count ? (100 * state.step) / state.count : 0) + "%";
      label.textContent = `bước ${state.step}/${state.count}`;
      play.textContent = state.playing ? "⏸" : "⏯";
    }
    function dispatch(action) {
      const prev = state.step;
      state = reduce(state, action);
      syncTimer();
      paint();
      if (state.step !== prev) opts.onStep(state.step, { animate: !reduced && Math.abs(state.step - prev) === 1 });
    }

    container.appendChild(el);
    paint();
    opts.onStep(0, { animate: false });

    return {
      el,
      set(count) {
        state = { step: 0, count, playing: false };
        syncTimer();
        paint();
        opts.onStep(0, { animate: false });
      },
      goto(step) { dispatch({ type: "goto", step }); },
      play() { if (!state.playing) dispatch({ type: "toggle" }); },
      destroy() { state = { ...state, playing: false }; syncTimer(); el.remove(); },
    };
  }

  const api = { reduce, intervalFor, mount };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.StepPlayer = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
