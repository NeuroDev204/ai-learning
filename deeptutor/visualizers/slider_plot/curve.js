// Chia đồ thị y = fn(x) thành các đoạn liền; nhấc bút ở NaN và ở cực (tiệm cận đứng).
// Cực được nhận ra bằng giá trị giữa hai mẫu liền nhau: hàm liên tục thì điểm giữa nằm gần hai đầu,
// còn qua cực (1/x, tan) thì điểm giữa vọt ra xa hơn cả chiều cao khung.
(function (root) {
  function curveSegments(fn, x0, x1, n, yr) {
    const H = yr[1] - yr[0], segs = [];
    let cur = [], prev = null;
    for (let k = 0; k <= n; k++) {
      const x = x0 + ((x1 - x0) * k) / n, y = fn(x);
      if (!Number.isFinite(y)) { if (cur.length) segs.push(cur); cur = []; prev = null; continue; }
      if (prev) {
        const ym = fn((prev[0] + x) / 2), lo = Math.min(prev[1], y), hi = Math.max(prev[1], y);
        if (!Number.isFinite(ym) || ym < lo - H || ym > hi + H) { segs.push(cur); cur = []; }
      }
      cur.push([x, y]);
      prev = [x, y];
    }
    if (cur.length) segs.push(cur);
    return segs;
  }
  const api = { curveSegments };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.CurveLogic = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
