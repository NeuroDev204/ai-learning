#!/usr/bin/env node
// CLI: payload flow_replay (JSON, stdin) -> SVG tĩnh khung cuối (stdout). Dùng cho ghi chú (scripts/flow_figures.py).
const F = require("./flow.js");

let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (d) => (input += d));
process.stdin.on("end", () => {
  try {
    const model = F.normalize(JSON.parse(input));
    process.stdout.write(F.toSvg(model, F.layout(model), F.frame(model, model.steps.length), { static: true }));
  } catch (e) {
    process.stderr.write(`export-svg: ${e.message}\n`);
    process.exit(1);
  }
});
