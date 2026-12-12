const test = require("node:test");
const assert = require("node:assert/strict");
const A = require("./array.js");

const bubble = {
  array: [5, 2, 8],
  steps: [
    { pointers: { j: 0 }, compare: [0, 1], note: "so 5 với 2" },
    { pointers: { j: 0 }, swap: [0, 1], note: "đổi chỗ" },
    { pointers: { j: 1 }, compare: [1, 2], done: [2], note: "5 < 8, giữ" },
  ],
  caption: "c",
};

test("swap đổi ô nhưng giữ id của cột (để cột trượt)", () => {
  const m = A.normalize(bubble);
  assert.deepEqual(A.frame(m, 1).values, [5, 2, 8]);
  const f = A.frame(m, 2);
  assert.deepEqual(f.values, [2, 5, 8]);
  assert.equal(f.items[0].slot, 1); // cột mang số 5 (id 0) trượt sang ô 1
  assert.equal(f.items[1].slot, 0);
  assert.deepEqual([...f.swapped], [0, 1]);
});

test("pointers giữ lại khi bước sau không ghi; compare chỉ của bước hiện tại; done cộng dồn", () => {
  const m = A.normalize({ array: [1, 2], steps: [{ pointers: { i: 1 }, compare: [0, 1], note: "a" }, { done: [1], note: "b" }], caption: "c" });
  const f = A.frame(m, 2);
  assert.deepEqual(f.pointers, { i: 1 });
  assert.equal(f.compare.size, 0);
  assert.ok(f.done.has(1));
  assert.equal(A.frame(m, 0).note, "");
});

test("set ghi giá trị vào ô (insertion sort dịch phần tử, prefix sum)", () => {
  const m = A.normalize({ array: [1, 2, 3], steps: [{ set: { "1": 3, "2": 6 }, note: "cộng dồn" }], caption: "c" });
  assert.deepEqual(A.frame(m, 1).values, [1, 3, 6]);
});

test("chỉ số sai bị bỏ, không ném lỗi; dữ liệu hỏng thì báo lỗi rõ", () => {
  const m = A.normalize({ array: [3, 1], steps: [{ pointers: { i: 9, j: 1 }, swap: [0, 7], compare: [0], set: { "5": 1, "0": "x" }, done: [4, 1], note: "n" }], caption: "c" });
  const s = m.steps[0];
  assert.deepEqual(s.pointers, { j: 1 });
  assert.equal(s.swap, null);
  assert.equal(s.compare, null);
  assert.deepEqual(s.set, {});
  assert.deepEqual(s.done, [1]);
  assert.throws(() => A.normalize({ array: [1], steps: [{}] }));
  assert.throws(() => A.normalize({ array: [1, 2], steps: [] }));
  assert.throws(() => A.normalize(null));
});

test("chiều cao: nhỏ nhất vẫn > 0, lớn nhất = 1, mảng toàn số bằng nhau không chia cho 0", () => {
  const h = A.heights(A.normalize({ array: [-2, 0, 6], steps: [{ note: "n" }] }));
  assert.ok(h(-2) > 0 && h(6) === 1 && h(0) > h(-2));
  assert.equal(A.heights(A.normalize({ array: [4, 4], steps: [{ note: "n" }] }))(4), 0.6);
});

test("keyFrames: đầu, các lần đổi chỗ, cuối; tối đa max khung", () => {
  const steps = [];
  for (let i = 0; i < 9; i++) steps.push({ compare: [0, 1], note: "so" }, { swap: [0, 1], note: "đổi" });
  const m = A.normalize({ array: [1, 2], steps, caption: "c" });
  const ks = A.keyFrames(m, 6);
  assert.equal(ks.length, 6);
  assert.equal(ks[0], 0);
  assert.equal(ks[5], m.steps.length);
  assert.deepEqual(A.keyFrames(A.normalize(bubble), 6), [0, 2, 3]);
});

test("toSvg: SVG có tiêu đề, giá trị cuối, chữ đã escape, không cắt mất note dài thành lỗi", () => {
  const m = A.normalize({ ...bubble, title: "Sắp <xếp> & \"đổi\"" });
  const svg = A.toSvg(m);
  assert.ok(svg.startsWith("<svg") && svg.endsWith("</svg>"));
  assert.ok(svg.includes("Sắp &lt;xếp&gt; &amp; &quot;đổi&quot;"));
  assert.ok(svg.includes("Bước 3 (kết quả)") && svg.includes("Ban đầu"));
  assert.ok(!svg.includes("<xếp>"));
});
