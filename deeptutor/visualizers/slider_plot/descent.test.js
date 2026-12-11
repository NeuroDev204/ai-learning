const test = require("node:test");
const assert = require("node:assert/strict");
const D = require("./descent.js");

const sq = (x) => x * x;

test("descent shrinks toward 0", () => {
  const r = D.descentPath(sq, 3, 0.1, 10, [-5, 5]);
  assert.equal(r.points.length, 11);
  assert.ok(Math.abs(r.points[10][0]) < 0.4);
  assert.equal(r.stopped, null);
});

test("descentPath diverges", () => {
  const r = D.descentPath(sq, 3, 1.5, 50, [-5, 5]);
  assert.equal(r.stopped, "diverged");
  assert.ok(r.points.every(([x]) => x >= -5 && x <= 5));
});

test("non-finite stops", () => {
  const r = D.descentPath((x) => 1 / x, 0.5, 1, 5, [-5, 5]);
  assert.ok(r.points.every(([, y]) => Number.isFinite(y)));
});
