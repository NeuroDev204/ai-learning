// Parser biểu thức an toàn cho slider_plot: tokenizer + recursive descent, KHÔNG dùng eval/new Function.
// Ngữ pháp:  add := mul (('+'|'-') mul)*   mul := unary (('*'|'/') unary)*
//            unary := ('-'|'+') unary | pow   pow := atom ('^' unary)?   (lũy thừa kết hợp phải, -x^2 = -(x^2))
//            atom := số | hằng | biến | hàm '(' add (',' add)* ')' | '(' add ')'
(function (root) {
  const table = (o) => Object.assign(Object.create(null), o);
  const FUNCS = table({
    sin: [1, Math.sin], cos: [1, Math.cos], tan: [1, Math.tan], exp: [1, Math.exp], log: [1, Math.log],
    sqrt: [1, Math.sqrt], abs: [1, Math.abs], tanh: [1, Math.tanh],
    sigmoid: [1, (x) => 1 / (1 + Math.exp(-x))], relu: [1, (x) => Math.max(0, x)],
    max: [2, Math.max], min: [2, Math.min],
  });
  const CONSTS = table({ pi: Math.PI, e: Math.E });
  const has = (t, k) => Object.prototype.hasOwnProperty.call(t, k);
  const IDENT = /^[A-Za-z_][A-Za-z0-9_]*$/;

  function tokenize(src) {
    const re = /\s*(?:(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|(\S))/y;
    const out = [];
    let m;
    re.lastIndex = 0;
    while (re.lastIndex < src.length && (m = re.exec(src))) {
      if (m[1] !== undefined) out.push({ t: "num", v: parseFloat(m[1]) });
      else if (m[2] !== undefined) out.push({ t: "name", v: m[2] });
      else if (m[3] !== undefined) {
        if (!"+-*/^(),".includes(m[3])) throw new Error(`Ký tự không hỗ trợ: "${m[3]}"`);
        out.push({ t: m[3] });
      }
    }
    return out;
  }

  function compile(src, names) {
    if (typeof src !== "string" || !src.trim()) throw new Error("Biểu thức đang trống.");
    const vars = table({});
    for (const n of names || []) {
      if (!IDENT.test(n) || has(FUNCS, n) || has(CONSTS, n)) throw new Error(`Tên tham số không hợp lệ: "${n}"`);
      vars[n] = true;
    }
    const toks = tokenize(src);
    let i = 0;
    const peek = () => toks[i];
    const eat = (t) => {
      if (!toks[i] || toks[i].t !== t) throw new Error(t === ")" ? "Thiếu dấu đóng ngoặc )." : `Thiếu "${t}" ở vị trí ${i + 1}.`);
      return toks[i++];
    };

    function add() {
      let left = mul();
      while (peek() && (peek().t === "+" || peek().t === "-")) {
        const op = toks[i++].t, a = left, b = mul();
        left = op === "+" ? (s) => a(s) + b(s) : (s) => a(s) - b(s);
      }
      return left;
    }
    function mul() {
      let left = unary();
      while (peek() && (peek().t === "*" || peek().t === "/")) {
        const op = toks[i++].t, a = left, b = unary();
        left = op === "*" ? (s) => a(s) * b(s) : (s) => a(s) / b(s);
      }
      return left;
    }
    function unary() {
      if (peek() && peek().t === "-") { i++; const a = unary(); return (s) => -a(s); }
      if (peek() && peek().t === "+") { i++; return unary(); }
      return pow();
    }
    function pow() {
      const base = atom();
      if (peek() && peek().t === "^") { i++; const ex = unary(); return (s) => Math.pow(base(s), ex(s)); }
      return base;
    }
    function atom() {
      const tok = peek();
      if (!tok) throw new Error("Biểu thức bị cụt ở cuối.");
      if (tok.t === "num") { i++; const v = tok.v; return () => v; }
      if (tok.t === "(") { i++; const a = add(); eat(")"); return a; }
      if (tok.t === "name") {
        i++;
        const n = tok.v;
        if (has(FUNCS, n)) {
          if (!peek() || peek().t !== "(") throw new Error(`Hàm ${n} cần ngoặc, ví dụ ${n}(x).`);
          i++;
          const args = [add()];
          while (peek() && peek().t === ",") { i++; args.push(add()); }
          eat(")");
          const [arity, fn] = FUNCS[n];
          if (args.length !== arity) throw new Error(`Hàm ${n} cần ${arity} đối số, đang có ${args.length}.`);
          return arity === 1 ? (s) => fn(args[0](s)) : (s) => fn(args[0](s), args[1](s));
        }
        if (has(CONSTS, n)) { const v = CONSTS[n]; return () => v; }
        if (has(vars, n)) return (s) => (has(s, n) ? Number(s[n]) : NaN);
        throw new Error(`Tên lạ "${n}". Chỉ dùng: x, tham số đã khai báo, hằng pi/e, hàm ${Object.keys(FUNCS).join(", ")}.`);
      }
      if (tok.t === "*") throw new Error(`Thừa dấu "*" ở vị trí ${i + 1} (lũy thừa viết x^2, không viết x**2).`);
      throw new Error(`Không đọc được "${tok.t}" ở vị trí ${i + 1}.`);
    }

    const root = add();
    if (i < toks.length) {
      const t = toks[i];
      throw new Error(t.t === "name" || t.t === "num" || t.t === "("
        ? `Thiếu dấu * trước "${t.v ?? t.t}" (viết 2*x, không viết 2x).`
        : `Thừa "${t.t}" ở vị trí ${i + 1} (lũy thừa viết x^2, không viết x**2).`);
    }
    return (scope) => {
      const r = root(scope || {});
      return Number.isFinite(r) ? r : NaN;
    };
  }

  const api = { compile, FUNCTIONS: Object.keys(FUNCS), CONSTANTS: Object.keys(CONSTS) };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.ExprLogic = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
