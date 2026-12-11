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
