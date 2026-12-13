#!/usr/bin/env python3
"""Run every reproducer in tests/repro/ against an interpreter build and say, per
finding, whether it is fixed. Expected outcomes come from V8 (tests/tools/mkexpect.py),
never from the interpreter.

  python3 -I tests/repro.py path/to/wasm [--heavy]

A finding is FIXED when all its rows match, and OPEN otherwise. A control row ("c")
that stops matching is a REGRESSION. Exit 0 only when no control regressed.
Load rows use `--store` with `try FILE` ("ok"/"bad"); value rows use `wasm MODE FILE EXPORT`.
"""
import os, re, resource, subprocess, sys, tempfile
W = sys.argv[1]; HEAVY = '--heavy' in sys.argv[2:]
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'repro')
def limit():  # 3 GB of address space: a runaway grow fails here, not in the machine
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
def run(args, timeout=60):
    try:
        p = subprocess.run([W] + args, capture_output=True, text=True, timeout=timeout, preexec_fn=limit)
        return p.returncode, (p.stdout + p.stderr).strip().splitlines()[:1]
    except subprocess.TimeoutExpired:
        return 'timeout', []
def same(a, b):
    try: return float(a) == float(b)
    except ValueError: return a == b
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'expected.tsv'))][1:]
state, notes = {}, []
for finding, f, mode, ex, exp, heavy in rows:
    if heavy and not HEAVY:
        continue
    path = os.path.join(R, f)
    if exp == 'refuse' and f.endswith('.wat'):
        # Text: `--store`'s `try` loads some text that simple mode refuses (an open question
        # for the text path), so a text refusal is judged by simple mode, calling the
        # file's own first export (a missing export also prints "bad wasm").
        name = re.search(r'\(export "([^"]*)"', open(path).read(), re.S)
        if not name:
            sys.exit(f'{f}: no export to call')
        rc, out = run([mode, path, name.group(1)])
        got = f'{out[0] if out else ""} (rc {rc})'
        ok = rc == 4 and out == ['bad wasm']
    elif exp in ('refuse', 'load-ok'):
        with tempfile.NamedTemporaryFile('w', suffix='.s', delete=False) as s:
            s.write(f'try {path}\n')
        rc, out = run([mode, '--store', s.name]); os.unlink(s.name)
        got = out[0] if out else f'rc {rc}'
        ok = got == ('bad' if exp == 'refuse' else 'ok')
    else:
        rc, out = run([mode, path, ex], timeout=120 if heavy else 60)
        got = f'{out[0] if out else ""} (rc {rc})'
        ok = (rc == 6) if exp == 'trap' else (rc == 0) if exp == 'ran' else (rc == 0 and out and same(out[0], exp))
    state.setdefault(finding, []).append(ok)
    if not ok:
        notes.append(f'  {finding:>3} {f} {mode} {ex}: expected {exp}, got {got}')
fixed = [k for k, v in state.items() if k != 'c' and all(v)]
open_ = [k for k, v in state.items() if k != 'c' and not all(v)]
reg = [n for n in notes if n.strip().startswith('c ')]
print('\n'.join(notes))
print(f'FIXED {len(fixed)}: {" ".join(sorted(fixed))}')
print(f'OPEN {len(open_)}: {" ".join(sorted(open_))}')
print(f'controls: {sum(state.get("c", []))} of {len(state.get("c", []))} match' + ('' if not reg else ' -- REGRESSION'))
if not HEAVY: print('(heavy rows skipped: 38, 39; pass --heavy)')
sys.exit(1 if reg else 0)
