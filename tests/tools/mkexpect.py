#!/usr/bin/env python3
"""Build tests/repro/expected.tsv: the right outcome of every reproducer, taken from a
reference engine, never from the interpreter.

  python3 -I tests/tools/mkexpect.py WAT2WASM NODE

- A file named NN-text-*.wat tests the interpreter's text parser. It is fed to the
  interpreter as text. Its expected outcome is wabt's parse (refused if wabt can't
  parse it), then V8's validation and run of the binary.
- Every other .wat is assembled once by wabt into NAME.wasm, which is committed, and
  the binary is what the interpreter is fed.
- Expectations come from V8 (`tools/v8expect.js`): a value per export that takes no
  parameters, a trap, or an invalid module.
- OVERRIDES carries the rows V8 can't decide: --wasm1 strictness, and imports V8
  isn't given.
Columns: finding, file, mode, export, expect, heavy.
  expect = refuse | trap | load-ok | ran (exit 0, any value) | <value>.
"""
import json, os, subprocess, sys
WAT2WASM, NODE = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(os.path.dirname(HERE), 'repro')
HEAVY = {'38', '39', '40'}
# (file, mode, export) -> expect, for what V8 can't judge.
OVERRIDES = {
    ('13-text-t35.wat', '--wasm1', 'f'): 'refuse',           # data with no offset is not 1.0 text
    ('37-d09-import-plus-defined-table.wasm', '--post', 'f'): 'load-ok',  # V8 isn't given spectest
    ('22-ref_func_via_global.wasm', '--post', 'main'): 'ran',             # returns a funcref: any value, exit 0
    ('26-results_17.wasm', '--post', 'main'): 'load-ok',                  # 17 results: the cap is at decode
}
WASM1 = {  # rows also run under --wasm1: file -> expect (None = same as --post)
    '31-d01-loop-typeidx-br.wasm': 'refuse',                  # a type-index block type is multi-value: not 1.0 (Duet, D2)
    '35-d05a-select-unreachable.wasm': None,
    '04-depth-core.wasm': None,                               # Duet's 1.0 depth case
    '34-d04-wasm1-accepts-post.wasm': 'refuse',               # ruling: --wasm1 is strict 1.0
    '13-text-t35.wat': 'refuse',
}
def v8(path):
    out = subprocess.run([NODE, os.path.join(HERE, 'v8expect.js'), path], capture_output=True, text=True, check=True, timeout=60).stdout  # a reproducer that doesn't end on V8 fails loudly, not forever
    return json.loads(out.rstrip('\n').split('\n')[-1])  # '\n' only: splitlines also splits on U+2028, which JSON.stringify leaves in export names
rows = []
for name in sorted(os.listdir(R)):
    if not name.endswith(('.wat', '.wasm')) or name == 'expected.tsv':
        continue
    finding = name.split('-')[0]
    stem, ext = os.path.splitext(name)
    if ext == '.wasm' and os.path.exists(os.path.join(R, stem + '.wat')):
        continue                      # the assembled twin of a .wat; its row comes from the .wat
    text = '-text-' in name
    fed = name
    if ext == '.wat':
        target = os.path.join(R, stem + '.wasm') if not text else os.path.join(HERE, '_tmp.wasm')
        # --no-check: wabt only parses; V8 judges validity (wabt's validator lags on subtyping).
        a = subprocess.run([WAT2WASM, '--enable-all', '--no-check', os.path.join(R, name), '-o', target], capture_output=True, text=True)
        if a.returncode != 0:
            if not text and os.path.exists(target) and subprocess.run(['git', '-C', R, 'ls-files', '--error-unmatch', stem + '.wasm'], capture_output=True).returncode == 0:
                pass                          # wabt can't write it (GC text); the committed binary (wasm-tools) stands
            elif not text:
                print(f'SKIP {name}: wabt cannot assemble it and no binary is committed ({a.stderr.strip().splitlines()[0][:90]})')
                continue
            else:
                rows.append((finding, fed, '--post', '*', 'refuse')); continue
        if not text:
            fed = stem + '.wasm'
        o = v8(target)
        if text: os.remove(target)
    else:
        o = v8(os.path.join(R, name))
    if not o['valid']:
        rows.append((finding, fed, '--post', '*', 'refuse'))
    elif o['err'].startswith('inst:') and not o['results']:
        rows.append((finding, fed, '--post', '*', 'load-ok'))
    elif not o['results'] or all(v == 'void' for v in o['results'].values()):
        rows.append((finding, fed, '--post', '*', 'load-ok'))
    else:
        for ex, v in sorted(o['results'].items()):
            if v == 'void': continue
            rows.append((finding, fed, '--post', ex, 'trap' if v.startswith(('trap', 'inst')) else v.rstrip('n')))
out = []
for f, fed, mode, ex, exp in rows:
    exp = OVERRIDES.get((fed, mode, ex), exp)
    out.append((f, fed, mode, ex, exp))
    if fed.startswith('34-wasm1-') and fed not in WASM1:
        WASM1[fed] = 'refuse'                                 # post-1.0 features: refused under --wasm1
    if fed in WASM1:
        out.append((f, fed, '--wasm1', ex, OVERRIDES.get((fed, '--wasm1', ex), WASM1[fed] or exp)))
with open(os.path.join(R, 'expected.tsv'), 'w') as w:
    w.write('finding\tfile\tmode\texport\texpect\theavy\n')
    for f, fed, mode, ex, exp in out:
        w.write(f'{f}\t{fed}\t{mode}\t{ex}\t{exp}\t{"heavy" if f in HEAVY else ""}\n')
print(len(out), 'rows')
