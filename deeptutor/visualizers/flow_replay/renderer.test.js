// Chạy renderer.js trong vm với DOM giả tối thiểu để ghim hành vi: SVG hỏng -> hiện lỗi, SVG tốt -> hiện hình.
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const F = require("./flow.js");
const example = require("./example.json");

function run(parse) {
  const mk = (tag) => ({ tag, className: "", textContent: "", children: [], replaceChildren(...c) { this.children = c; }, appendChild(c) { this.children.push(c); }, remove() {} });
  const root = mk("main");
  const handlers = {};
  const posted = [];
  const sandbox = {
    document: { getElementById: () => root, createElement: mk, importNode: (n) => ({ ...mk("svg"), querySelectorAll: () => [], n }), body: { offsetHeight: 99 } },
    DOMParser: function () { this.parseFromString = parse; },
    window: {
      FlowLogic: F,
      StepPlayer: { mount: (c, o) => { o.onStep(0, { animate: false }); return { destroy() {}, goto() {}, play() {} }; } },
      addEventListener: (t, h) => { handlers[t] = h; },
      parent: { postMessage: (m) => posted.push(m) },
      matchMedia: () => ({ matches: false }),
    },
  };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, "renderer.js"), "utf8"), sandbox);
  handlers.message({ data: { type: "deeptutor:visualization:render", payload: { format: "json", data: example } } });
  return { root, posted };
}

test("parsererror -> hiện 'Không vẽ được hình: SVG không hợp lệ' và báo resize", () => {
  const { root, posted } = run(() => ({ querySelector: (q) => (q === "parsererror" ? {} : null), documentElement: { localName: "html" } }));
  assert.equal(root.children.length, 1);
  assert.equal(root.children[0].className, "error");
  assert.equal(root.children[0].textContent, "Không vẽ được hình: SVG không hợp lệ");
  assert.ok(posted.some((m) => m.type === "deeptutor:visualization:resize"));
});

test("gốc không phải svg -> cũng báo lỗi", () => {
  const { root } = run(() => ({ querySelector: () => null, documentElement: { localName: "div" } }));
  assert.equal(root.children[0].className, "error");
});

test("SVG hợp lệ -> không có lỗi, có hình", () => {
  const { root } = run(() => ({ querySelector: () => null, documentElement: { localName: "svg" } }));
  assert.ok(root.children.length >= 3);
  assert.ok(!root.children.some((c) => c.className === "error"));
});
