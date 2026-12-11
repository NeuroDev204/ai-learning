// Số mong đợi lấy từ NumPy (C-order, stride tính theo số phần tử):
// np.arange(24).reshape(2,3,4).strides // 8 == (12,4,1)
const test = require("node:test");
const assert = require("node:assert/strict");
const T = require("./tensor.js");

test("strides theo C-order", () => {
  assert.deepEqual(T.strides([2, 3, 4]), [12, 4, 1]);
  assert.deepEqual(T.strides([5]), [1]);
});

test("offset và unravel là nghịch đảo của nhau", () => {
  assert.equal(T.offset([1, 2, 3], [12, 4, 1]), 23);
  assert.deepEqual(T.unravel(23, [2, 3, 4]), [1, 2, 3]);
  assert.deepEqual(T.unravel(0, [2, 3, 4]), [0, 0, 0]);
});

test("reshape chỉ hợp lệ khi tích giữ nguyên", () => {
  assert.equal(T.canReshape([2, 3, 4], [6, 4]), true);
  assert.equal(T.canReshape([2, 3, 4], [5, 5]), false);
});

test("transpose hoán vị cả shape và strides, bộ nhớ không đổi", () => {
  assert.deepEqual(T.transpose([2, 3, 4], [12, 4, 1], [2, 0, 1]), { shape: [4, 2, 3], strides: [1, 12, 4] });
  assert.throws(() => T.transpose([2, 3], [3, 1], [0, 0]));
});

test("validateShape báo lỗi tiếng Việt khi vượt giới hạn", () => {
  assert.equal(typeof T.validateShape([2, 9]), "string");
  assert.equal(typeof T.validateShape([1, 2, 3, 4, 5]), "string");
  assert.equal(typeof T.validateShape([]), "string");
  assert.equal(typeof T.validateShape([2, 1.5]), "string");
  assert.equal(typeof T.validateShape("2,3"), "string");
  assert.equal(T.validateShape([2, 3]), null);
});

test("isContiguous bỏ qua chiều size 1 (khớp NumPy c_contiguous)", () => {
  assert.equal(T.isContiguous([2, 3, 4], [12, 4, 1]), true);
  assert.equal(T.isContiguous([4, 2, 3], [1, 12, 4]), false);
  // np.zeros((1,3,4)).transpose(1,0,2): shape (3,1,4), strides (4,12,1) -> c_contiguous=True
  assert.equal(T.isContiguous([3, 1, 4], [4, 12, 1]), true);
});

test("formatValue rút gọn số thập phân cho vừa ô", () => {
  assert.equal(T.formatValue(23), "23");
  assert.equal(T.formatValue(3.7036800000000003), "3.7");
  assert.equal(T.formatValue(-0.53), "-0.53");
  assert.equal(T.formatValue(0.000123456), "0.000123");
});

test("readingOrder contiguous", () => assert.deepEqual(T.readingOrder([2, 3], [3, 1]), [0, 1, 2, 3, 4, 5]));
test("readingOrder transposed", () => assert.deepEqual(T.readingOrder([3, 2], [1, 3]), [0, 3, 1, 4, 2, 5]));
test("animSteps one per element when small", () => assert.equal(T.animSteps([...Array(24).keys()], 4).length, 24));
test("animSteps groups rows when > 24", () => {
  const g = T.animSteps([...Array(64).keys()], 8);
  assert.equal(g.length, 8);
  assert.deepEqual(g[1], [8, 9, 10, 11, 12, 13, 14, 15]);
});
test("axisClasses", () => {
  assert.deepEqual(T.axisClasses(3), ["c-batch", "c-seq", "c-d"]);
  assert.deepEqual(T.axisClasses(4), ["c-batch", "c-head", "c-seq", "c-d"]);
  assert.deepEqual(T.axisClasses(1), ["c-d"]);
});
test("animSteps caps 4096 elements at 64 steps (autoplay ≈ 10 s)", () => {
  const g = T.animSteps([...Array(4096).keys()], 8);
  assert.ok(g.length <= 64, `got ${g.length}`);
  assert.equal(g.flat().length, 4096);
});
