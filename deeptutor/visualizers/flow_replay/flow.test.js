const test = require("node:test");
const assert = require("node:assert/strict");
const F = require("./flow.js");

const N = (...ids) => ids.map((id) => ({ id, label: id }));

test("normalize bỏ tham chiếu sai", () => {
  const m = F.normalize({
    nodes: N("a", "b"),
    edges: [{ from: "a", to: "b" }, { from: "a", to: "zz" }],
    steps: [{ lit: ["a", "zz"], values: { a: "1", zz: "2" } }],
  });
  assert.equal(m.edges.length, 1);
  assert.deepEqual(m.steps[0].lit, ["a"]);
  assert.deepEqual(m.steps[0].values, { a: "1" });
});

test("normalize ném khi < 2 nút hoặc 0 bước", () => {
  assert.throws(() => F.normalize({ nodes: N("a"), steps: [{ lit: ["a"] }] }), /nút/);
  assert.throws(() => F.normalize({ nodes: N("a", "b"), steps: [] }), /bước/);
});

test("layout tầng theo đường dài nhất", () => {
  const m = F.normalize({
    nodes: N("a", "b", "c"),
    edges: [{ from: "a", to: "b" }, { from: "b", to: "c" }, { from: "a", to: "c" }],
    steps: [{ lit: ["a"] }],
  });
  const { pos } = F.layout(m);
  assert.deepEqual([pos.a.layer, pos.b.layer, pos.c.layer], [0, 1, 2]);
});

test("layout xử lý vòng", () => {
  const m = F.normalize({
    nodes: N("p", "l", "g", "u"),
    edges: [{ from: "p", to: "l" }, { from: "l", to: "g" }, { from: "g", to: "u" }, { from: "u", to: "p" }],
    steps: [{ lit: ["p"] }],
  });
  const lay = F.layout(m);
  assert.deepEqual([...lay.back], [3]);
  assert.equal(lay.pos.p.layer, 0);
  assert.equal(lay.pos.u.layer, 3);
});

test("frame cộng dồn", () => {
  const m = F.normalize({
    nodes: [{ id: "a", label: "a", value: "0" }, { id: "b", label: "b" }],
    edges: [{ from: "a", to: "b" }],
    steps: [{ lit: ["a"] }, { lit: ["b"], values: { a: "0.1" } }],
  });
  const f = F.frame(m, 2);
  assert.deepEqual([...f.lit].sort(), ["a", "b"]);
  assert.deepEqual([...f.fresh], ["b"]);
  assert.ok(f.edges.has(0));
  assert.equal(f.values.a, "0.1");
  assert.equal(F.frame(m, 0).lit.size, 0);
  assert.equal(F.frame(m, 1).values.a, "0");
});

test("toSvg escape", () => {
  const m = F.normalize({ nodes: [{ id: "a", label: 'a<b & "c"' }, { id: "b", label: "b" }], steps: [{ lit: ["a"] }] });
  const svg = F.toSvg(m, F.layout(m), F.frame(m, 1), {});
  assert.ok(svg.includes("a&lt;b &amp; &quot;c&quot;"));
  assert.ok(!svg.includes("a<b"));
  assert.ok(!svg.includes("foreignObject"));
});

test("toSvg static có nền và caption", () => {
  const m = F.normalize({ caption: "Chú thích X", nodes: N("a", "b"), edges: [{ from: "a", to: "b" }], steps: [{ lit: ["a"] }] });
  const svg = F.toSvg(m, F.layout(m), F.frame(m, 1), { static: true });
  assert.ok(svg.includes("<rect"));
  assert.ok(svg.includes("Chú thích X"));
  assert.ok(svg.includes('data-node="a"') && svg.includes('data-edge="0"'));
});

test("cạnh bỏ tầng không chui xuyên nút ở giữa", () => {
  // Đường bỏ tầng giờ là đường vuông góc: lấy mẫu đúng kiểu đường (assertNoEdgeCrossesNode), không coi là Bezier.
  const p = { nodes: N("a", "b", "c"), edges: [{ from: "a", to: "b" }, { from: "b", to: "c" }, { from: "a", to: "c" }], steps: [{ lit: ["a"] }] };
  assertNoEdgeCrossesNode(p);
  const lay = F.layout(F.normalize(p));
  assert.ok(lay.pos.a.y >= 24 && lay.height > lay.boxH + 48);
});

// Lấy mẫu mọi đoạn của path (M/L thẳng, C Bezier bậc 3) -> mảng điểm.
function samplePath(d) {
  const toks = d.match(/[MLC]|-?\d+(\.\d+)?/g);
  const pts = [];
  let cur = null, i = 0;
  while (i < toks.length) {
    const c = toks[i++];
    const n = () => Number(toks[i++]);
    if (c === "M") { cur = [n(), n()]; pts.push(cur); }
    else if (c === "L") {
      const q = [n(), n()];
      for (let k = 1; k <= 50; k++) pts.push([cur[0] + (q[0] - cur[0]) * k / 50, cur[1] + (q[1] - cur[1]) * k / 50]);
      cur = q;
    } else {
      const p = [cur, [n(), n()], [n(), n()], [n(), n()]];
      for (let k = 1; k <= 100; k++) {
        const t = k / 100, u = 1 - t;
        pts.push([0, 1].map((j) => u ** 3 * p[0][j] + 3 * u * u * t * p[1][j] + 3 * u * t * t * p[2][j] + t ** 3 * p[3][j]));
      }
      cur = p[3];
    }
  }
  return pts;
}

function assertNoEdgeCrossesNode(payload) {
  const m = F.normalize(payload);
  const lay = F.layout(m);
  const svg = F.toSvg(m, lay, F.frame(m, 1), {});
  m.edges.forEach((e, i) => {
    const d = svg.match(new RegExp(`data-edge="${i}"[^>]* d="([^"]+)"`))[1];
    for (const [x, y] of samplePath(d)) {
      assert.ok(x >= 0 && x <= lay.width && y >= 0 && y <= lay.height, `cạnh ${i} ra ngoài khung tại (${x},${y})`);
      for (const n of m.nodes) {
        if (n.id === e.from || n.id === e.to) continue;
        const p = lay.pos[n.id];
        assert.ok(!(x > p.x && x < p.x + lay.boxW && y > p.y && y < p.y + lay.boxH), `cạnh ${i} xuyên nút ${n.id} tại (${x},${y})`);
      }
    }
  });
}

test("không cạnh nào xuyên nút khác: hàng đơn", () => {
  assertNoEdgeCrossesNode({ nodes: N("a", "b", "c"), edges: [{ from: "a", to: "b" }, { from: "b", to: "c" }, { from: "a", to: "c" }], steps: [{ lit: ["a"] }] });
});

test("không cạnh nào xuyên nút khác: nhiều hàng, nguồn/đích không ở hàng trên", () => {
  assertNoEdgeCrossesNode({
    nodes: N("a", "d", "b", "c"),
    edges: [{ from: "a", to: "b" }, { from: "b", to: "c" }, { from: "d", to: "c" }, { from: "d", to: "b" }],
    steps: [{ lit: ["a"] }],
  });
});

test("không cạnh nào xuyên nút khác: có vòng quay ngược ở cột nhiều hàng", () => {
  assertNoEdgeCrossesNode({
    nodes: N("a", "x", "b", "y", "c"),
    edges: [{ from: "a", to: "b" }, { from: "x", to: "b" }, { from: "b", to: "c" }, { from: "y", to: "c" }, { from: "c", to: "a" }, { from: "c", to: "x" }],
    steps: [{ lit: ["a"] }],
  });
});

test("cạnh bỏ tầng không bị chắn thì giữ đường cong thẳng, không chiếm chỗ phía trên", () => {
  const payload = {
    nodes: N("a", "m", "q", "c"),
    edges: [{ from: "a", to: "m" }, { from: "a", to: "q" }, { from: "m", to: "c" }, { from: "q", to: "c" }, { from: "a", to: "c" }],
    steps: [{ lit: ["a"] }],
  };
  const lay = F.layout(F.normalize(payload));
  assert.equal(lay.skip.size, 0);
  assert.equal(lay.nodesTop, 24);
  assertNoEdgeCrossesNode(payload);
});

test("height khớp phần vòng trên/dưới mà toSvg vẽ", () => {
  const m = F.normalize({
    nodes: N("a", "b", "c"),
    edges: [{ from: "a", to: "b" }, { from: "b", to: "c" }, { from: "a", to: "c" }, { from: "c", to: "a" }],
    steps: [{ lit: ["a"] }],
  });
  const lay = F.layout(m);
  assert.equal(lay.skip.size, 1);
  assert.equal(lay.back.size, 1);
  assert.equal(lay.pos.a.y, lay.nodesTop);
  assert.ok(lay.height >= lay.nodesBottom + 24 + 28);
});

const textOf = (svg, id) => {
  const g = svg.match(new RegExp(`<g data-node="${id}"[\\s\\S]*?</g>`))[0];
  return [...g.matchAll(/<text[^>]*>([^<]*)<\/text>/g)].map((m) => m[1]).join("").replace(/\s+/g, "");
};

test("giá trị 40 ký tự và nhãn 60 ký tự hiện đủ, không cắt", () => {
  const label = "Nhãn rất dài gồm nhiều từ để thử ngắt dòng trong nút số 1234567"; // 60+ ký tự
  const value = "[0.123456, 0.234567, 0.345678, 0.456789]"; // 40 ký tự
  assert.equal(value.length, 40);
  const payload = { nodes: [{ id: "a", label: label.slice(0, 60), value }, { id: "b", label: "b" }], edges: [{ from: "a", to: "b" }], steps: [{ lit: ["a", "b"] }] };
  const m = F.normalize(payload);
  const lay = F.layout(m);
  const svg = F.toSvg(m, lay, F.frame(m, 1), {});
  assert.equal(textOf(svg, "a"), label.slice(0, 60).replace(/\s+/g, "") + value.replace(/\s+/g, ""));
  assert.ok(!svg.includes("…"));
  assert.ok(lay.boxH > 56);
  assertNoEdgeCrossesNode({ ...payload, nodes: [...payload.nodes, { id: "c", label: label.slice(0, 60), value }], edges: [{ from: "a", to: "b" }, { from: "b", to: "c" }, { from: "a", to: "c" }, { from: "c", to: "a" }] });
});

test("giá trị dài chỉ xuất hiện ở bước sau vẫn được tính vào cỡ nút", () => {
  const value = "x".repeat(40);
  const m = F.normalize({ nodes: N("a", "b"), edges: [{ from: "a", to: "b" }], steps: [{ lit: ["a"], values: { a: value } }] });
  const lay = F.layout(m);
  assert.equal(textOf(F.toSvg(m, lay, F.frame(m, 1), {}), "a"), "a" + value);
  assert.ok(lay.boxH > 56 || lay.boxW > 120);
});

test("nút ngắn có cỡ tối thiểu 140x66 (chữ to hơn)", () => {
  const lay = F.layout(F.normalize({ nodes: N("a", "b"), edges: [{ from: "a", to: "b" }], steps: [{ lit: ["a"] }] }));
  assert.deepEqual([lay.boxW, lay.boxH], [140, 66]);
});

const wellFormed = (svg) => {
  assert.ok(!/[\x00-\x08\x0B\x0C\x0E-\x1F]/.test(svg));
  assert.ok(!/[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF]/.test(svg));
};

test("ký tự XML cấm và surrogate lẻ bị bỏ khỏi SVG", () => {
  const m = F.normalize({
    title: "t\u0008", nodes: [{ id: "a\u0001", label: "x\u0008y\uD83D z", value: "\uDE00v\uFFFE" }, { id: "b", label: "b" }],
    edges: [{ from: "a\u0001", to: "b", label: "e\u000B" }], steps: [{ lit: ["a\u0001"] }],
  });
  const svg = F.toSvg(m, F.layout(m), F.frame(m, 1), { static: true });
  wellFormed(svg);
  assert.ok(svg.includes(">xy z<") || textOf(svg, "a").includes("xyz"));
});

test("chuỗi emoji dài không sinh surrogate lẻ khi ngắt dòng", () => {
  const e = "😀".repeat(60);
  const m = F.normalize({ nodes: [{ id: "a", label: e, value: "😀".repeat(40) }, { id: "b", label: "b" }], edges: [{ from: "a", to: "b" }], steps: [{ lit: ["a"] }] });
  const svg = F.toSvg(m, F.layout(m), F.frame(m, 1), {});
  wellFormed(svg);
  assert.equal(textOf(svg, "a"), e + "😀".repeat(40));
});

test("export-svg CLI in SVG tĩnh có caption", () => {
  const { execFileSync } = require("node:child_process");
  const example = require("node:fs").readFileSync(require("node:path").join(__dirname, "example.json"), "utf8");
  const cap = JSON.parse(example).caption;
  assert.ok(cap);
  const out = execFileSync("node", [require("node:path").join(__dirname, "export-svg.js")], { input: example, encoding: "utf8" });
  assert.ok(out.startsWith("<svg"));
  assert.ok(out.includes("</svg>"));
  assert.ok(out.includes(F.esc(cap.split(" ")[0])));
  assert.throws(() => execFileSync("node", [require("node:path").join(__dirname, "export-svg.js")], { input: "{}", stdio: "pipe" }));
});

test("caption dài 400 ký tự hiện đủ trong SVG tĩnh và SVG cao thêm", () => {
  const words = Array.from({ length: 80 }, (_, i) => `từ${String(i).padStart(2, "0")}`);
  const cap = words.join(" ").slice(0, 400);
  const m = F.normalize({ caption: cap, nodes: N("a", "b"), edges: [{ from: "a", to: "b" }], steps: [{ lit: ["a"] }] });
  const lay = F.layout(m);
  const svg = F.toSvg(m, lay, F.frame(m, 1), { static: true });
  wellFormed(svg);
  const texts = [...svg.matchAll(/<text [^>]*>([^<]*)<\/text>/g)].map((x) => x[1]);
  const got = texts.filter((t) => /^từ\d\d/.test(t)).join(" ");
  assert.equal(got, cap);
  const lines = texts.filter((t) => /^từ\d\d/.test(t)).length;
  assert.ok(lines > 3);
  const h = Number(/viewBox="0 0 \d+ (\d+)"/.exec(svg)[1]);
  assert.ok(h >= lay.height + lines * 18, `cao ${h} < ${lay.height + lines * 18}`);
});

// Nhãn mũi tên không được đè lên nút (nút vẽ sau nên che mất chữ), kể cả nhãn dài và mũi tên chéo.
const overlapsNode = (box, lay) => Object.values(lay.pos).some((p) =>
  box.x0 < p.x + lay.boxW && box.x1 > p.x && box.y0 < p.y + lay.boxH && box.y1 > p.y);

test("nhãn mũi tên không đè lên nút (cạnh kề, chéo, nhãn dài)", () => {
  const m = F.normalize({
    nodes: [{ id: "z", label: "Logits thô", value: "[1000.0, 1001.0, 1002.0]" }, { id: "o", label: "Tràn số e^1000" },
      { id: "c", label: "Tìm max c = 1002" }, { id: "s", label: "Trừ max (logits - c)" }, { id: "y", label: "Xác suất ổn định" }],
    edges: [{ from: "z", to: "o", label: "tính trực tiếp" }, { from: "z", to: "c", label: "tìm lớn nhất" },
      { from: "c", to: "s", label: "dịch chuyển" }, { from: "s", to: "y", label: "mũ và chia tổng" },
      { from: "o", to: "y", label: "một nhãn rất là dài hai dòng" }],
    steps: [{ lit: ["z"], note: "n" }], caption: "c",
  });
  const lay = F.layout(m);
  m.edges.forEach((e, i) => {
    const lb = F.edgeLabel(e, i, lay);
    assert.ok(lb, "edge " + i);
    assert.equal(overlapsNode(lb.box, lay), false, `nhãn "${e.label}" đè nút`);
    assert.ok(lb.box.x0 >= 0 && lb.box.x1 <= lay.width, `nhãn "${e.label}" ra ngoài hình`);
  });
});

test("khoảng giữa các cột đủ rộng cho nhãn dài nhất của cạnh kề", () => {
  const m = F.normalize({ nodes: N("a", "b"), edges: [{ from: "a", to: "b", label: "mười ba chữ cái ok" }],
    steps: [{ lit: ["a"], note: "n" }], caption: "c" });
  const lay = F.layout(m);
  const lb = F.edgeLabel(m.edges[0], 0, lay);
  assert.ok(lb.box.x1 - lb.box.x0 <= lay.gapX, "nhãn rộng hơn khe giữa hai cột");
});

test("nhãn nằm trong SVG sau khi vẽ nút (không bị nút che)", () => {
  const m = F.normalize({ nodes: N("a", "b"), edges: [{ from: "a", to: "b", label: "trừ min" }], steps: [{ lit: ["a", "b"], note: "n" }], caption: "c" });
  const svg = F.toSvg(m, F.layout(m), F.frame(m, 1), {});
  assert.ok(svg.lastIndexOf("trừ min") > svg.lastIndexOf("data-node"));
});
