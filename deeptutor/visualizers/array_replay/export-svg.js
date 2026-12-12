#!/usr/bin/env node
// CLI: payload array_replay (JSON, stdin) -> SVG tĩnh dải các khung quan trọng (stdout). Dùng cho ghi chú (scripts/flow_figures.py).
const A = require("./array.js");

let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (d) => (input += d));
process.stdin.on("end", () => {
  try {
    process.stdout.write(A.toSvg(A.normalize(JSON.parse(input))));
  } catch (e) {
    process.stderr.write(`export-svg: ${e.message}\n`);
    process.exit(1);
  }
});
