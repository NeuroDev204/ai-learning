// Gradient descent trên y = fn(x): x ← x − lr·f'(x), đạo hàm số trung tâm.
// Dừng (không thêm điểm hỏng) khi x văng ra ngoài khung hoặc y không xác định: "lr quá lớn".
(function (root) {
  function descentPath(fn, x0, lr, steps, xRange) {
    const points = [[x0, fn(x0)]];
    let x = x0;
    for (let k = 0; k < steps; k++) {
      const h = 1e-4 * Math.max(1, Math.abs(x));
      const next = x - (lr * (fn(x + h) - fn(x - h))) / (2 * h);
      const y = fn(next);
      if (!Number.isFinite(next) || next < xRange[0] || next > xRange[1] || !Number.isFinite(y)) return { points, stopped: "diverged" };
      points.push([next, y]);
      x = next;
    }
    return { points, stopped: null };
  }
  const api = { descentPath };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.DescentLogic = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
