"""Run with python3 tests/text_review.py ./wasm. No assembler required."""
from pathlib import Path
import subprocess
import sys
import tempfile

wasm = Path(sys.argv[1]).resolve()
failures = []


def check(label, args, stdout, rc=0, stderr='', timeout=10):
    try:
        p = subprocess.run([wasm, *args], cwd=root, capture_output=True, timeout=timeout)
        got = (p.returncode, p.stdout, p.stderr)
    except subprocess.TimeoutExpired:
        got = 'timeout'
    expected = (rc, stdout.encode(), stderr.encode())
    print(label, got)
    if got != expected:
        failures.append(label)
        print('  expected', expected)


def wat(label, module, value, *, post=False, name='f', timeout=10):
    (root / 'm.wat').write_text(module)
    args = (['--post'] if post else []) + ['m.wat', name]
    if value is None:
        check(label, args, '', 4, 'bad wasm\n')
    else:
        check(label, args, str(value) + '\n', timeout=timeout)


def function(body, result='i32'):
    return f'(module (func (export "f") (result {result}) {body}))'


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    wat('A9', '(module (func $f (result i32) i32.const 7) (export "f" (func $f)))', 7)
    wat('A9 forward', '(module (export "f" (func $f)) (func) (func $f (result i32) i32.const 8))', 8)
    wat('A9 unknown', '(module (func (export "f")) (export "x" (func $x)))', None)
    wat('A9 duplicate', '(module (func $f (export "f")) (func $f))', None)
    wat('A10', '(module (global $g i32 (i32.const 5)) (func (export "f") (result i32) global.get $g))', 5)
    wat('A10 flat and folded', '''(module (global i32 (i32.const 2))
         (func (export "f") (result i32) i32.const 3 global.set $g
           (global.set $g (i32.add (global.get $g) (global.get 0))) global.get $g)
         (global $g (mut i32) (i32.const 1)))''', 5)
    wat('A10 unknown', function('global.get $missing'), None)
    wat('A10 duplicate', '''(module (global $g i32 (i32.const 1)) (global $g i32 (i32.const 2))
         (func (export "f")))''', None)

    pair = function('(block (result i32 i32) i32.const 1 i32.const 2) i32.add')
    wat('A11', pair, 3, post=True)
    wat('A11 wasm1', pair, None)
    wat('A11 empty', function('block (result) end i32.const 4'), 4, post=True)
    loop = function('i32.const 5 loop $l (param i32) (result i32) end')
    wat('A11 loop', loop, 5, post=True)
    wat('A11 wasm1 param', loop, None)
    wat('A11 if', function('''i32.const 5 (if (param i32) (result i32) (i32.const 1)
         (then i32.const 2 i32.add) (else))'''), 7, post=True)
    wat('A11 nested', function('''(block $outer (result i32)
         i32.const 3 i32.const 4 block (; comment ;) (param i32 i32)
         (result i32) i32.add end)'''), 7, post=True)
    wat('A11 order', function('block (result) (param i32) end i32.const 1'), None, post=True)
    wat('A11 bad stack', function('block (param i32) (result i32) end'), None, post=True)
    # The first inferred type is () -> i32, the second belongs to the block.
    wat('A11 type order', '''(module (func (export "f") (result i32)
         block (result i32) (result i32) i32.const 3 i32.const 4 end i32.add)
         (func (type 1) i32.const 0 i32.const 1) (func (param f64)))''', 7, post=True)
    wat('A11 signed index 64', '(module ' + '(type (func)) ' * 63 +
        pair[len('(module '):], 3, post=True)

    wat('A12 start', '''(module (start $s) (func $s)
         (func (export "f") (result i32) i32.const 1))''', 1)
    wat('A12 elem', '''(module (table 1 funcref) (elem (i32.const 0) $f) (func $f)
         (func (export "g") (result i32) i32.const 1))''', 1, name='g')
    wat('A12 targets', '''(module (type (func (result i32))) (global $g (mut i32) (i32.const 0))
         (table 1 funcref) (start $s) (elem (i32.const 0) $read)
         (func (export "f") (result i32) i32.const 0 call_indirect (type 0))
         (func $s i32.const 9 global.set $g)
         (func $read (result i32) call $later) (func $later (result i32) global.get $g))''', 9)

    # The old reader takes over five seconds here. Allow ample startup time.
    wat('A13 padded', function('(i64.const ' + '0' * 100000 + '1)', 'i64'), 1, timeout=2)
    wat('A13 global', '(module (global i64 (i64.const -0x' + '0' * 100000 +
        'A)) (func (export "f") (result i64) global.get 0))', -10, timeout=2)
    for token, value in [('9223372036854775807', 2**63-1), ('-0_9223372036854775808', -2**63),
                         ('-0x08000_0000_0000_0000', -2**63), ('-9223372036854775809', None),
                         ('9223372036854775808', None), ('0x1_', None), ('1__2', None)]:
        wat('A13 ' + token, function('i64.const ' + token, 'i64'), value)

    for n in (64, 65):
        expected = 'void' if n == 64 else None
        for op in ('block', 'loop', 'i32.const 1 if'):
            wat(f'A14 {op} {n}', function((op + ' ') * n + 'end ' * n, ''), expected)
        wat(f'A14 folded {n}', function('(block ' * n + ')' * n, ''), expected)
        wat(f'A14 mixed {n}', function('block ' * 32 + '(block ' * (n-32) +
            ')' * (n-32) + ' end' * 32, ''), expected)
        expr = '(i32.add (i32.const 1) ' * n + '(i32.const 1)' + ')' * n
        wat(f'folded operands {n}', function(expr), 65 if n == 64 else None)

    (root / 'host.wat').write_text('(module (table 1 funcref) (func (export "J") (result i32) i32.const 74))')
    share = ['--post', '--share', 'host.wat', 'script']
    (root / 'script').write_bytes(b'J\nshare a\0b\n')
    check('M5', share, 'i32 74\n', 4, 'bad wasm\n')
    (root / 'script').write_bytes(b'J\nshare missing.wasm\n')
    check('M7', share, 'i32 74\n', 3, 'could not read the file\n')
    wat('escapes and index', r'(module (func (result i32) i32.const 7) (export "\"\\" (func 0)))',
        7, name='"\\')

if failures:
    sys.exit('Failed: ' + ', '.join(failures))
