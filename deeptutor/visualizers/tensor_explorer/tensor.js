// Logic tensor thuần (không DOM): dùng trong renderer (globalThis.TensorLogic) và trong node --test.
// Quy ước NumPy C-order; stride tính theo số phần tử, không nhân itemsize.
(function (root) {
  const MAX_DIMS = 4;
  const MAX_SIZE = 8;

  function strides(shape) {
    const out = new Array(shape.length);
    let step = 1;
    for (let k = shape.length - 1; k >= 0; k--) {
      out[k] = step;
      step *= shape[k];
    }
    return out;
  }

  function offset(index, st) {
    return index.reduce((sum, i, k) => sum + i * st[k], 0);
  }

  function unravel(flat, shape) {
    const st = strides(shape);
    return st.map((s, k) => Math.floor(flat / s) % shape[k]);
  }

  const product = (shape) => shape.reduce((a, b) => a * b, 1);

  function canReshape(shape, newShape) {
    return validateShape(newShape) === null && product(shape) === product(newShape);
  }

  function transpose(shape, st, perm) {
    const ok = perm.length === shape.length && [...perm].sort((a, b) => a - b).every((p, k) => p === k);
    if (!ok) throw new Error("Thứ tự chiều không hợp lệ: phải là một hoán vị của 0.." + (shape.length - 1));
    return { shape: perm.map((p) => shape[p]), strides: perm.map((p) => st[p]) };
  }

  function validateShape(shape) {
    if (!Array.isArray(shape)) return "Shape phải là một danh sách số, ví dụ [2, 3].";
    if (shape.length < 1 || shape.length > MAX_DIMS) return `Shape phải có từ 1 đến ${MAX_DIMS} chiều (đang có ${shape.length}).`;
    for (const n of shape) {
      if (!Number.isInteger(n) || n < 1 || n > MAX_SIZE) return `Mỗi chiều phải là số nguyên từ 1 đến ${MAX_SIZE} (gặp ${n}).`;
    }
    return null;
  }

  // Giống NumPy c_contiguous: chiều size 1 không ảnh hưởng, stride của nó bỏ qua.
  function isContiguous(shape, st) {
    const want = strides(shape);
    return shape.every((n, i) => n === 1 || st[i] === want[i]);
  }

  // 3 chữ số có nghĩa cho số thập phân để vừa ô; số nguyên giữ nguyên.
  const formatValue = (v) => (Number.isInteger(v) ? String(v) : String(+v.toPrecision(3)));

  // Offset bộ nhớ của từng phần tử theo thứ tự đọc (row-major) của view.
  function readingOrder(shape, st) {
    return Array.from({ length: product(shape) }, (_, f) => offset(unravel(f, shape), st));
  }

  // Nhóm phần tử bay cùng một bước: ít (≤ 24) thì từng phần tử, nhiều thì từng hàng (chiều cuối);
  // tối đa 64 bước để tự chạy ≈ 10 s kể cả tensor 8×8×8×8.
  function animSteps(order, lastDim) {
    const size = order.length <= 24 ? 1 : Math.max(lastDim, Math.ceil(order.length / 64));
    const out = [];
    for (let i = 0; i < order.length; i += size) out.push(order.slice(i, i + size));
    return out;
  }

  // Màu theo chiều, đếm từ cuối: d, seq, head, batch (giống quy ước attention b·h·s·d).
  const AXES = { 1: ["c-d"], 2: ["c-seq", "c-d"], 3: ["c-batch", "c-seq", "c-d"], 4: ["c-batch", "c-head", "c-seq", "c-d"] };
  const axisClasses = (ndim) => AXES[ndim].slice();

  const api = { readingOrder, animSteps, axisClasses, strides, offset, unravel, canReshape, transpose, validateShape, product, isContiguous, formatValue, MAX_DIMS, MAX_SIZE };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.TensorLogic = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
