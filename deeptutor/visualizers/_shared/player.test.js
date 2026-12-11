const test = require("node:test");
const assert = require("node:assert/strict");
const P = require("./player.js");

const s0 = { step: 0, count: 5, playing: false };

test("next/prev kẹp biên", () => {
  assert.equal(P.reduce(s0, { type: "prev" }).step, 0);
  assert.equal(P.reduce({ ...s0, step: 5 }, { type: "next" }).step, 5);
});

test("tick dừng ở cuối", () => {
  const s = P.reduce({ ...s0, step: 4, playing: true }, { type: "tick" });
  assert.deepEqual([s.step, s.playing], [5, false]);
});

test("toggle ở cuối thì chạy lại từ đầu", () => {
  const s = P.reduce({ ...s0, step: 5 }, { type: "toggle" });
  assert.deepEqual([s.step, s.playing], [0, true]);
});

test("goto pauses and clamps", () => {
  const s = P.reduce({ ...s0, playing: true }, { type: "goto", step: 99 });
  assert.deepEqual([s.step, s.playing], [5, false]);
});

test("intervalFor", () => {
  assert.equal(P.intervalFor(5), 800);
  assert.equal(P.intervalFor(24), 416);
  assert.equal(P.intervalFor(4096), 150);
});
