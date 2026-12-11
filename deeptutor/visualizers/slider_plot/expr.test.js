const test = require("node:test");
const assert = require("node:assert/strict");
const { compile } = require("./expr.js");

const at = (src, names, vars) => compile(src, names)(vars);

test("thứ tự phép tính và lũy thừa kết hợp phải", () => {
  assert.equal(at("2+3*x^2", ["x"], { x: 2 }), 14);
  assert.equal(at("2^3^2", [], {}), 512);
  assert.equal(at("-x^2", ["x"], { x: 3 }), -9);
  assert.equal(at("(1+2)*(3-1)/4", [], {}), 1.5);
  assert.equal(at("2*-3", [], {}), -6);
});

test("hàm và hằng có sẵn", () => {
  assert.equal(at("sigmoid(0)", [], {}), 0.5);
  assert.equal(at("relu(-1)+max(1,2)", [], {}), 2);
  assert.equal(at("a*sin(pi/2)", ["a"], { a: 3 }), 3);
  assert.ok(Math.abs(at("log(e)", [], {}) - 1) < 1e-12);
  assert.equal(at("1.5e2", [], {}), 150);
});

test("điểm không xác định trả NaN (để ngắt đường)", () => {
  assert.ok(Number.isNaN(at("log(x)", ["x"], { x: -1 })));
  assert.ok(Number.isNaN(at("1/x", ["x"], { x: 0 })));
  assert.ok(Number.isNaN(at("sqrt(x)", ["x"], { x: -4 })));
});

test("biểu thức sai hoặc tên lạ bị từ chối bằng lỗi tiếng Việt", () => {
  for (const [src, names] of [["2x", ["x"]], ["foo(1)", []], ["x**2", ["x"]], ["constructor", []], ["__proto__", []],
    ["x+", ["x"]], ["(x", ["x"]], ["max(1)", []], ["sin", []], ["", []], ["alert(1)", []], ["y", ["x"]]]) {
    assert.throws(() => compile(src, names), /./, src);
  }
});

test("lỗi hay gặp của model có gợi ý cách viết đúng", () => {
  assert.throws(() => compile("x**2", ["x"]), /x\^2/);
  assert.throws(() => compile("2x", ["x"]), /2\*x/);
});

test("biến không truyền giá trị thì ra NaN, không dùng giá trị lạ", () => {
  assert.ok(Number.isNaN(at("a+1", ["a"], {})));
});
