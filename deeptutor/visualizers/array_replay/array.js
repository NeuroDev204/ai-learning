// Logic mảng thuần (không DOM): dùng trong renderer (globalThis.ArrayLogic) và trong node --test.
// Mỗi phần tử giữ id (= vị trí ban đầu) để cột trượt sang ô mới khi bị hoán đổi.
(function (root) {
  const str = (v) => (v == null ? "" : String(v));
  const idx = (v, n) => (Number.isInteger(+v) && +v >= 0 && +v < n && str(v).trim() !== "" ? +v : null);
  const pair = (v, n) => {
    if (!Array.isArray(v) || v.length !== 2) return null;
    const a = idx(v[0], n), b = idx(v[1], n);
    return a == null || b == null ? null : [a, b];
  };

  function normalize(p) {
    if (!p || typeof p !== "object") throw new Error("Dữ liệu hình phải là một object JSON.");
    const array = (Array.isArray(p.array) ? p.array : []).map(Number).filter(Number.isFinite);
    if (array.length < 2) throw new Error("Cần \"array\" có ít nhất 2 số.");
    const n = array.length;
    const steps = (Array.isArray(p.steps) ? p.steps : []).filter((s) => s && typeof s === "object").map((s) => {
      const pointers = {};
      Object.entries(s.pointers && typeof s.pointers === "object" ? s.pointers : {}).forEach(([k, v]) => {
        if (idx(v, n) != null) pointers[str(k).slice(0, 8)] = +v;
      });
      const set = {};
      Object.entries(s.set && typeof s.set === "object" ? s.set : {}).forEach(([k, v]) => {
        if (idx(k, n) != null && Number.isFinite(Number(v))) set[+k] = Number(v);
      });
      return {
        pointers, set, compare: pair(s.compare, n), swap: pair(s.swap, n),
        done: (Array.isArray(s.done) ? s.done : []).map((v) => idx(v, n)).filter((v) => v != null),
        note: str(s.note),
      };
    });
    if (!steps.length) throw new Error("Cần ít nhất một bước trong \"steps\".");
    return { title: str(p.title), caption: str(p.caption), array, steps };
  }

  // Trạng thái sau k bước: items[id] = {value, slot}; pointers giữ giá trị gần nhất; compare/swap chỉ của bước k.
  function frame(model, k) {
    const upto = Math.max(0, Math.min(k, model.steps.length));
    const items = model.array.map((value, slot) => ({ id: slot, value, slot }));
    const at = (slot) => items.find((it) => it.slot === slot);
    let pointers = {};
    const done = new Set();
    let compare = [], swapped = [], changed = [];
    for (let i = 0; i < upto; i++) {
      const s = model.steps[i];
      pointers = Object.keys(s.pointers).length ? s.pointers : pointers;
      compare = s.compare || []; swapped = []; changed = [];
      if (s.swap && s.swap[0] !== s.swap[1]) {
        const a = at(s.swap[0]), b = at(s.swap[1]);
        a.slot = s.swap[1]; b.slot = s.swap[0];
        swapped = s.swap;
      }
      Object.entries(s.set).forEach(([slot, v]) => { at(+slot).value = v; changed.push(+slot); });
      s.done.forEach((d) => done.add(d));
    }
    const values = model.array.map((_, slot) => at(slot).value);
    return { items, values, pointers, done, compare: new Set(compare), swapped: new Set(swapped), changed: new Set(changed), note: upto ? model.steps[upto - 1].note : "" };
  }

  // Chiều cao cột 0..1 theo giá trị (cột nhỏ nhất vẫn nhìn thấy; chịu được số âm).
  function heights(model) {
    const all = model.array.concat(...model.steps.map((s) => Object.values(s.set)));
    const lo = Math.min(...all), hi = Math.max(...all);
    return (v) => (hi === lo ? 0.6 : 0.15 + 0.85 * (v - lo) / (hi - lo));
  }

  // ---- SVG tĩnh cho ghi chú: dải ô các khung quan trọng (đầu, các lần đổi chỗ/ghi đè, cuối), tối đa 6 khung. ----
  const C = { bg: "#242220", ink: "#f1ede7", muted: "#a8a29c", faint: "#857e78", line: "#4a4542", bar: "#7fb2ff", chg: "#ff9f5a", done: "#6fd39a" };
  const PTR = ["#ff9f5a", "#7fb2ff", "#b99bff", "#6fd39a"];
  const XML_BAD = /[\x00-\x08\x0B\x0C\x0E-\x1F￾￿]|[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF]/g;
  const esc = (s) => String(s).replace(XML_BAD, "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  const fmt = (v) => String(Math.round(v * 1000) / 1000);
  function wrap(s, n) {
    const out = [];
    let cur = "";
    for (const w of str(s).split(/\s+/).filter(Boolean)) {
      if (cur && Array.from(cur).length + Array.from(w).length + 1 > n) { out.push(cur); cur = w; } else cur = cur ? cur + " " + w : w;
    }
    if (cur) out.push(cur);
    return out;
  }

  function keyFrames(model, max) {
    const S = model.steps.length;
    const moves = [];
    model.steps.forEach((s, i) => { if ((s.swap && s.swap[0] !== s.swap[1]) || Object.keys(s.set).length) moves.push(i + 1); });
    let mid = moves.filter((k) => k !== S);
    const room = max - 2;
    if (mid.length > room) mid = Array.from({ length: room }, (_, j) => mid[Math.round(j * (mid.length - 1) / Math.max(1, room - 1))]);
    return [...new Set([0, ...mid, S])].sort((a, b) => a - b);
  }

  function toSvg(model, opts) {
    const o = opts || {};
    const ks = keyFrames(model, o.max || 6);
    const n = model.array.length, h = heights(model);
    const PW = 300, BAR = 110, COLS = Math.min(3, ks.length), GAP = 16, PAD = 20;
    const names = [...new Set(model.steps.flatMap((s) => Object.keys(s.pointers)))];
    const PH = 34 + BAR + 22 + names.length * 16 + 16 + 3 * 15;
    const rows = Math.ceil(ks.length / COLS);
    const capLines = wrap(model.caption, Math.floor((PAD * 2 + COLS * PW + (COLS - 1) * GAP) / 7.5));
    const W = PAD * 2 + COLS * PW + (COLS - 1) * GAP;
    const top = model.title ? 44 : PAD;
    const H = top + rows * PH + (rows - 1) * GAP + (capLines.length ? 10 + capLines.length * 18 : 0) + PAD;
    const t = (x, y, size, fill, s, extra) => `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" text-anchor="middle"${extra || ""}>${esc(s)}</text>`;
    const out = [`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family="system-ui,-apple-system,Segoe UI,sans-serif" role="img" aria-label="${esc(model.title || "Thuật toán trên mảng")}">`,
      `<rect width="${W}" height="${H}" rx="14" fill="${C.bg}"/>`];
    if (model.title) out.push(t(W / 2, 30, 18, C.ink, model.title, ' font-weight="700"'));
    ks.forEach((k, idx) => {
      const fr = frame(model, k);
      const x0 = PAD + (idx % COLS) * (PW + GAP), y0 = top + Math.floor(idx / COLS) * (PH + GAP);
      const cw = (PW - 20) / n, base = y0 + 34 + BAR;
      out.push(`<rect x="${x0}" y="${y0}" width="${PW}" height="${PH}" rx="10" fill="#2a2725" stroke="${C.line}"/>`);
      out.push(t(x0 + PW / 2, y0 + 20, 13, C.muted, k === 0 ? "Ban đầu" : k === model.steps.length ? `Bước ${k} (kết quả)` : `Bước ${k}`, ' font-weight="600"'));
      fr.values.forEach((v, slot) => {
        const bh = Math.round(h(v) * (BAR - 18)), bx = x0 + 10 + slot * cw, bw = Math.min(cw - 6, 40);
        const hot = fr.swapped.has(slot) || fr.compare.has(slot) || fr.changed.has(slot);
        const fill = hot ? C.chg : fr.done.has(slot) ? C.done : C.bar;
        out.push(`<rect x="${bx + (cw - bw) / 2}" y="${base - bh}" width="${bw}" height="${bh}" rx="5" fill="${fill}"/>`);
        out.push(t(bx + cw / 2, base - bh - 5, 12, hot ? C.chg : C.ink, fmt(v), ' font-weight="700" font-family="ui-monospace,Menlo,Consolas,monospace"'));
        out.push(t(bx + cw / 2, base + 14, 10, C.faint, slot));
      });
      const used = {};
      names.forEach((name, i) => {
        const slot = fr.pointers[name];
        if (slot == null) return;
        const row = used[slot] = (used[slot] || 0) + 1;
        // Mũi tên vẽ bằng path (font của trình xem ảnh có thể thiếu ký tự ▲).
        const cx = x0 + 10 + slot * cw + cw / 2, y = base + 22 + row * 15, col = PTR[i % PTR.length];
        out.push(`<path d="M${cx - 12},${y - 1} l4,-8 l4,8 z" fill="${col}"/>`);
        out.push(`<text x="${cx - 2}" y="${y}" font-size="12" fill="${col}" font-weight="700">${esc(name)}</text>`);
      });
      wrap(fr.note, 40).slice(0, 3).forEach((line, j) =>
        out.push(t(x0 + PW / 2, y0 + PH - 3 * 15 + j * 15 + 4, 12, C.ink, line)));
    });
    capLines.forEach((line, i) => out.push(t(W / 2, H - PAD - (capLines.length - 1 - i) * 18, 13, C.muted, line)));
    out.push("</svg>");
    return out.join("");
  }

  const api = { normalize, frame, heights, keyFrames, toSvg };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.ArrayLogic = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
