// Logic luồng thuần (không DOM): dùng trong renderer (globalThis.FlowLogic) và trong node --test.
// Màu ghi thẳng vào thuộc tính SVG (lấy từ _shared/theme.css) để GitHub hiện đúng mà không cần CSS ngoài.
(function (root) {
  const KINDS = ["input", "op", "output", "warn"];
  const GAP_X = 60, GAP_Y = 28, PAD = 24, BACK_BASE = 28, BACK_STEP = 14, SKIP_BASE = 14, CAP_LINE = 18;
  const C = {
    bg: "#242220", ink: "#f1ede7", muted: "#a8a29c", faint: "#857e78", line: "#4a4542", soft: "#2e2b29", chg: "#ff9f5a",
    input: "#7fb2ff", op: "#b99bff", output: "#6fd39a", warn: "#ff7a7a",
  };

  // XML 1.0 cấm ký tự điều khiển C0 (trừ tab/LF/CR), U+FFFE/FFFF và surrogate lẻ: bỏ hết ở đây, nơi duy nhất chữ vào SVG.
  const XML_BAD = /[\x00-\x08\x0B\x0C\x0E-\x1F\uFFFE\uFFFF]|[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF]/g;
  const esc = (s) => String(s).replace(XML_BAD, "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  // Ngắt dòng theo từ; từ dài hơn n thì ngắt cứng theo ký tự Unicode (không tách cặp surrogate). Không bỏ chữ nào.
  function wrapText(s, n) {
    const lines = [];
    let cur = "";
    for (const w of s.split(/\s+/).filter(Boolean)) {
      let chars = Array.from(w);
      while (chars.length > n) {
        if (cur) { lines.push(cur); cur = ""; }
        lines.push(chars.slice(0, n).join(""));
        chars = chars.slice(n);
      }
      const rest = chars.join("");
      if (cur && Array.from(cur).length + chars.length + 1 > n) { lines.push(cur); cur = rest; } else cur = cur ? cur + " " + rest : rest;
    }
    if (cur) lines.push(cur);
    return lines;
  }
  // Mọi nút cùng cỡ: chọn bề ngang nhỏ nhất cho ít dòng nhất, chiều cao theo số dòng nhãn/giá trị dài nhất.
  const LINE_L = 19, LINE_V = 17, LINE_E = 15, CH = 7.2;  // LINE_E: dòng nhãn mũi tên; CH: bề rộng ước lượng một ký tự cỡ 12
  function boxDims(model) {
    const { nodes, steps } = model;
    const vals = [...nodes.map((n) => n.value), ...steps.flatMap((st) => Object.values(st.values))];
    let best = null;
    for (const w of [140, 160, 180, 200, 220]) {
      const cap = Math.floor((w - 18) / 8.4);
      const ll = Math.max(...nodes.map((n) => wrapText(n.label, cap).length), 1);
      const vl = Math.max(...vals.map((v) => wrapText(v, cap).length));
      if (!best || ll + vl < best.ll + best.vl) best = { w, cap, ll, vl };
    }
    return { w: best.w, cap: best.cap, h: Math.max(66, 18 + best.ll * LINE_L + best.vl * LINE_V + (best.vl ? 4 : 0)) };
  }
  const str = (v) => (v == null ? "" : String(v));

  function normalize(payload) {
    const p = payload || {};
    const seen = new Set();
    const nodes = [];
    for (const n of Array.isArray(p.nodes) ? p.nodes : []) {
      if (!n || n.id == null || seen.has(String(n.id))) continue;
      const id = String(n.id);
      seen.add(id);
      nodes.push({ id, label: n.label == null ? id : str(n.label), value: n.value == null ? "" : str(n.value), kind: KINDS.includes(n.kind) ? n.kind : "op" });
    }
    if (nodes.length < 2) throw new Error("Cần ít nhất 2 nút hợp lệ để vẽ luồng.");
    const edges = (Array.isArray(p.edges) ? p.edges : [])
      .filter((e) => e && seen.has(str(e.from)) && seen.has(str(e.to)))
      .map((e) => ({ from: str(e.from), to: str(e.to), label: str(e.label) }));
    const steps = (Array.isArray(p.steps) ? p.steps : []).filter(Boolean).map((s) => {
      const values = {};
      for (const [k, v] of Object.entries(s.values && typeof s.values === "object" ? s.values : {})) if (seen.has(k)) values[k] = str(v);
      return { lit: (Array.isArray(s.lit) ? s.lit : []).map(str).filter((id) => seen.has(id)), note: str(s.note), values };
    });
    if (steps.length === 0) throw new Error("Cần ít nhất 1 bước để phát lại luồng.");
    return { title: str(p.title), caption: str(p.caption), nodes, edges, steps };
  }

  // Đường cong nối thẳng phải-giữa của nguồn tới trái-giữa của đích: [x1,y1,cx1,cy1,cx2,cy2,x2,y2].
  function straightCurve(a, b, bx) {
    const x1 = a.x + bx.w, y1 = a.y + bx.h / 2, x2 = b.x, y2 = b.y + bx.h / 2;
    const dx = Math.max(24, (x2 - x1) / 2);
    return [x1, y1, x1 + dx, y1, x2 - dx, y2, x2, y2];
  }
  const bez = (a, b, c, d, t) => { const u = 1 - t; return u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d; };
  const straight = (a, b, bx) => {
    const [x1, y1, c1x, c1y, c2x, c2y, x2, y2] = straightCurve(a, b, bx);
    return Array.from({ length: 41 }, (_, k) => [bez(x1, c1x, c2x, x2, k / 40), bez(y1, c1y, c2y, y2, k / 40)]);
  };

  // Nhãn mũi tên ngắt dòng theo từ (≤ 14 ký tự một dòng); rộng ước lượng theo số ký tự.
  function labelLines(label) {
    const out = [];
    let cur = "";
    for (const w of str(label).split(/\s+/).filter(Boolean)) {
      if (cur && Array.from(cur).length + Array.from(w).length + 1 > 14) { out.push(cur); cur = w; } else cur = cur ? cur + " " + w : w;
    }
    if (cur) out.push(cur);
    return out;
  }
  const labelWidth = (lines) => Math.max(0, ...lines.map((l) => Array.from(l).length)) * CH + 8;

  function layout(model) {
    const { nodes, edges } = model;
    const bx = boxDims(model);
    // DFS theo thứ tự nút: cạnh đi tới nút đang nằm trên đường đi hiện tại là cạnh quay ngược.
    const state = {};
    const back = new Set();
    const visit = (id) => {
      state[id] = 1;
      edges.forEach((e, i) => {
        if (e.from !== id) return;
        if (state[e.to] === 1) back.add(i);
        else if (!state[e.to]) visit(e.to);
      });
      state[id] = 2;
    };
    nodes.forEach((n) => { if (!state[n.id]) visit(n.id); });

    const layer = {};
    nodes.forEach((n) => { layer[n.id] = 0; });
    for (let pass = 0; pass < nodes.length; pass++) {
      edges.forEach((e, i) => { if (!back.has(i)) layer[e.to] = Math.max(layer[e.to], layer[e.from] + 1); });
    }
    // Khe giữa hai cột phải đủ rộng cho nhãn dài nhất của mũi tên nối hai cột kề nhau.
    const gapX = Math.max(GAP_X, ...edges.map((e, i) => (!back.has(i) && layer[e.to] - layer[e.from] === 1 && e.label ? labelWidth(labelLines(e.label)) + 16 : 0)));
    const cols = [];
    nodes.forEach((n) => { (cols[layer[n.id]] = cols[layer[n.id]] || []).push(n.id); });
    const maxRows = Math.max(...cols.map((c) => (c ? c.length : 0)));
    const pos = {};
    cols.forEach((ids, l) => {
      (ids || []).forEach((id, r) => {
        pos[id] = { x: PAD + l * (bx.w + gapX), y: PAD + (maxRows - ids.length) * (bx.h + GAP_Y) / 2 + r * (bx.h + GAP_Y), layer: l };
      });
    });
    // Cạnh bỏ tầng chỉ vòng lên phía trên hàng nút khi đường cong thẳng bị một nút khác chắn.
    const skip = new Set();
    edges.forEach((e, i) => {
      if (back.has(i) || layer[e.to] - layer[e.from] < 2) return;
      const pts = straight(pos[e.from], pos[e.to], bx);
      const hit = nodes.some((n) => n.id !== e.from && n.id !== e.to && pts.some(([x, y]) =>
        x > pos[n.id].x - 6 && x < pos[n.id].x + bx.w + 6 && y > pos[n.id].y - 6 && y < pos[n.id].y + bx.h + 6));
      if (hit) skip.add(i);
    });
    const top = skip.size ? SKIP_BASE + BACK_STEP * (skip.size - 1) : 0;
    nodes.forEach((n) => { pos[n.id].y += top; });
    const nodesTop = PAD + top;
    const nodesBottom = nodesTop + maxRows * bx.h + (maxRows - 1) * GAP_Y;
    return {
      pos, back, skip, gapX, boxW: bx.w, boxH: bx.h, cap: bx.cap,
      width: PAD * 2 + cols.length * bx.w + (cols.length - 1) * gapX,
      height: nodesBottom + PAD + (back.size ? BACK_BASE + BACK_STEP * back.size : 0),
      nodesTop, nodesBottom,
    };
  }

  function frame(model, k) {
    const upto = Math.max(0, Math.min(k, model.steps.length));
    const lit = new Set();
    const fresh = new Set();
    const values = {};
    model.nodes.forEach((n) => { values[n.id] = n.value; });
    for (let i = 0; i < upto; i++) {
      fresh.clear();
      for (const id of model.steps[i].lit) {
        if (!lit.has(id)) fresh.add(id);
        lit.add(id);
      }
      Object.assign(values, model.steps[i].values);
    }
    const edges = new Set();
    model.edges.forEach((e, i) => { if (lit.has(e.from) && lit.has(e.to)) edges.add(i); });
    return { lit, fresh, edges, values, note: upto ? model.steps[upto - 1].note : "" };
  }

  const text = (x, y, size, fill, s, extra) =>
    `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" text-anchor="middle"${extra || ""}>${esc(s)}</text>`;

  function nodeSvg(n, p, fr, lay) {
    const isFresh = fr.fresh.has(n.id), isLit = fr.lit.has(n.id);
    const state = isFresh ? "lit fresh" : isLit ? "lit" : "dim";
    const stroke = isFresh ? C.chg : isLit ? C[n.kind] : C.line;
    const fill = isFresh ? `fill="${C.chg}" fill-opacity=".2"` : isLit ? `fill="${C[n.kind]}" fill-opacity=".12"` : `fill="${C.soft}"`;
    const ink = isLit ? C.ink : C.faint;
    const v = str(fr.values[n.id]);
    const W = lay.boxW, H = lay.boxH, cx = p.x + W / 2;
    const rect = `<rect x="${p.x}" y="${p.y}" width="${W}" height="${H}" rx="12" ${fill} stroke="${stroke}" stroke-width="${isFresh ? 2.5 : isLit ? 1.8 : 1.2}"${isFresh ? ' filter="url(#flow-glow)"' : ""}/>`;
    const ls = wrapText(n.label, lay.cap), vs = wrapText(v, lay.cap);
    // Khối chữ (nhãn rồi giá trị) căn giữa theo chiều dọc của nút; không cắt chữ nào.
    const block = ls.length * LINE_L + vs.length * LINE_V + (vs.length ? 4 : 0);
    let y = p.y + (H - block) / 2;
    const label = ls.map((l) => text(cx, (y += LINE_L) - 5, 15, ink, l, ' font-weight="600"')).join("") + (vs.length ? (y += 4, "") : "")
      + vs.map((l) => text(cx, (y += LINE_V) - 4, 13, isLit ? C[n.kind] : C.faint, l, ' font-family="ui-monospace,Menlo,Consolas,monospace" font-weight="600"')).join("");
    return `<g data-node="${esc(n.id)}" class="node kind-${n.kind} ${state}"${isLit ? "" : ' opacity=".55"'}><title>${esc(n.label)}${v ? ": " + esc(v) : ""}</title>${rect}${label}</g>`;
  }

  // Hình học mũi tên: đường đi d và at(t) = điểm trên đường để đặt nhãn (đường vuông góc chỉ có một điểm).
  function edgeGeom(e, i, lay) {
    const a = lay.pos[e.from], b = lay.pos[e.to];
    if (lay.back.has(i) || lay.skip.has(i)) {
      // Đường vuông góc: ra khỏi nút ở bên phải, đi dọc theo khe giữa các cột, vòng qua hàng nút, vào nút đích ở bên trái.
      const isBack = lay.back.has(i);
      const rank = [...(isBack ? lay.back : lay.skip)].indexOf(i);
      const off = 10 + 4 * (rank % 4);
      const x1 = a.x + lay.boxW, y1 = a.y + lay.boxH / 2, x2 = b.x, y2 = b.y + lay.boxH / 2;
      const gx1 = x1 + off, gx2 = x2 - off;
      const yy = isBack ? lay.nodesBottom + BACK_BASE + BACK_STEP * rank : lay.nodesTop - SKIP_BASE - BACK_STEP * rank;
      return { d: `M${x1},${y1} L${gx1},${y1} L${gx1},${yy} L${gx2},${yy} L${gx2},${y2} L${x2},${y2}`, at: () => [(gx1 + gx2) / 2, yy], below: isBack };
    }
    const [x1, y1, c1x, c1y, c2x, c2y, x2, y2] = straightCurve(a, b, { w: lay.boxW, h: lay.boxH });
    return { d: `M${x1},${y1} C${c1x},${c1y} ${c2x},${c2y} ${x2},${y2}`, at: (t) => [bez(x1, c1x, c2x, x2, t), bez(y1, c1y, c2y, y2, t)], below: false };
  }

  function edgeSvg(e, i, lay, fr) {
    const lit = fr.edges.has(i);
    const color = lit ? (fr.fresh.has(e.to) ? C.chg : C.muted) : C.line;
    const head = lit ? "lit" : "dim";
    return `<path data-edge="${i}" class="edge ${head}" d="${edgeGeom(e, i, lay).d}" fill="none" stroke="${color}" stroke-width="${lit ? 2.4 : 1.4}" stroke-linecap="round" marker-end="url(#flow-ah-${head})"/>`;
  }

  // Nhãn đặt trên đường (đường vòng ngược: dưới đường), thử vài điểm dọc mũi tên để không đè nút; box = hình chữ nhật chữ chiếm.
  function edgeLabel(e, i, lay) {
    const lines = labelLines(e.label);
    if (!lines.length) return null;
    const g = edgeGeom(e, i, lay), w = labelWidth(lines), n = lines.length;
    const rects = Object.values(lay.pos);
    let best = null;
    for (const t of [.5, .35, .65, .25, .75, .2, .8]) {
      const [x, y] = g.at(t);
      const y1 = g.below ? y + 5 + n * LINE_E : y - 2, y0 = y1 - (n - 1) * LINE_E - 14 - (g.below ? 0 : 3);
      const box = { x0: x - w / 2, x1: x + w / 2, y0, y1 };
      const cand = { lines, x, y: g.below ? y + 5 + LINE_E - 3 : y - 5 - (n - 1) * LINE_E, box };
      if (!rects.some((p) => box.x0 < p.x + lay.boxW && box.x1 > p.x && box.y0 < p.y + lay.boxH && box.y1 > p.y)) return cand;
      best = best || cand;
    }
    return best;
  }

  function labelSvg(e, i, lay, fr) {
    const lb = edgeLabel(e, i, lay);
    if (!lb) return "";
    const fill = fr.edges.has(i) ? C.muted : C.faint;
    // Viền nền là một chữ riêng nằm dưới (không dùng paint-order: nhiều trình vẽ SVG bỏ qua nên viền che mất chữ).
    return lb.lines.map((l, j) => text(lb.x, lb.y + j * LINE_E, 12, "none", l, ` stroke="${C.bg}" stroke-width="4" stroke-linejoin="round"`)
      + text(lb.x, lb.y + j * LINE_E, 12, fill, l, ' font-weight="500"')).join("");
  }

  function wrap(s, n) {
    const lines = [];
    let cur = "";
    for (const w of s.split(/\s+/).filter(Boolean)) {
      if (cur && cur.length + w.length + 1 > n) { lines.push(cur); cur = w; } else cur = cur ? cur + " " + w : w;
    }
    if (cur) lines.push(cur);
    return lines;
  }

  function toSvg(model, lay, fr, opts) {
    const o = opts || {};
    const caption = o.static ? wrap(model.caption, Math.max(20, Math.floor(lay.width / 7))) : [];
    const height = lay.height + (caption.length ? caption.length * CAP_LINE + 8 : 0);
    const head = (id, fill) => `<marker id="flow-ah-${id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${fill}"/></marker>`;
    const parts = [
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${lay.width} ${height}" width="${lay.width}" height="${height}" font-family="system-ui,-apple-system,Segoe UI,sans-serif" role="img" aria-label="${esc(model.title || "Luồng")}">`,
      `<defs>${head("dim", C.line)}${head("lit", C.muted)}<filter id="flow-glow" x="-40%" y="-40%" width="180%" height="180%"><feDropShadow dx="0" dy="0" stdDeviation="5" flood-color="${C.chg}" flood-opacity=".6"/></filter></defs>`,
    ];
    if (o.static) parts.push(`<rect x="0" y="0" width="${lay.width}" height="${height}" fill="${C.bg}"/>`);
    model.edges.forEach((e, i) => parts.push(edgeSvg(e, i, lay, fr)));
    model.nodes.forEach((n) => parts.push(nodeSvg(n, lay.pos[n.id], fr, lay)));
    model.edges.forEach((e, i) => parts.push(labelSvg(e, i, lay, fr)));  // nhãn vẽ sau nút để không bị che
    caption.forEach((line, i) => parts.push(text(lay.width / 2, lay.height + 4 + (i + 1) * CAP_LINE - 4, 13, C.muted, line)));
    parts.push("</svg>");
    return parts.join("");
  }

  const api = { normalize, layout, frame, toSvg, esc, edgeLabel };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.FlowLogic = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
