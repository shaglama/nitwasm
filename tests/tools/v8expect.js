// For each .wasm: is it valid, and what does each export with no parameters return on V8?
// Prints one JSON object per line: {file, valid, err, results: {export: "value" | "trap: msg" | "inst: msg"}}.
const fs = require('fs');
for (const f of process.argv.slice(2)) {
  const b = fs.readFileSync(f); const o = { file: f, valid: WebAssembly.validate(b), err: '', results: {} };
  if (!o.valid) { try { new WebAssembly.Module(b); } catch (e) { o.err = String(e.message).slice(0, 120); } }
  else {
    const mod = new WebAssembly.Module(b);
    const ex = WebAssembly.Module.exports(mod).filter(e => e.kind === 'function').map(e => e.name);
    let inst = null;
    try { inst = new WebAssembly.Instance(mod, {}); } catch (e) { o.err = 'inst: ' + String(e.message).slice(0, 100); }
    for (const n of ex) {
      if (!inst) { o.results[n] = o.err; continue; }
      const fn = inst.exports[n];
      if (fn.length !== 0) continue;
      try { const r = fn(); o.results[n] = r === undefined ? 'void' : String(r); }
      catch (e) { o.results[n] = 'trap: ' + String(e.message).slice(0, 80); }
    }
  }
  console.log(JSON.stringify(o));
}
