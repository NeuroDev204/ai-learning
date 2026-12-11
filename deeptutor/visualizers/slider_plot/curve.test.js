const test = require("node:test");
const assert = require("node:assert/strict");
const { curveSegments } = require("./curve.js");

test("ngắt đường tại cực (1/x, tan) dù mẫu không rơi đúng cực", () => {
  assert.equal(curveSegments((x) => 1 / x, -2, 5, 400, [-10, 10]).length, 2);
  assert.equal(curveSegments(Math.tan, -8, 8, 400, [-10, 10]).length, 7); // 6 cực: ±π/2, ±3π/2, ±5π/2
});

test("không ngắt hàm liên tục, kể cả dốc", () => {
  assert.equal(curveSegments(Math.sin, -8, 8, 400, [-1.1, 1.1]).length, 1);
  assert.equal(curveSegments((x) => Math.tanh(50 * x), -2, 2, 400, [-1.1, 1.1]).length, 1);
});

test("NaN nhấc bút", () => {
  assert.equal(curveSegments((x) => (x < 0 ? NaN : Math.sqrt(x)), -4, 4, 400, [0, 2]).length, 1);
  assert.equal(curveSegments((x) => (Math.abs(x) < 1 ? NaN : x), -4, 4, 400, [-4, 4]).length, 2);
});
