# WebAssembly notes

Reference for this turn: `.tools/wasm_ref`, built from `wasm_ref.c`. Modules come from `.tools/wasm_suite`.

`output/runs.txt` has 40 cases. All 40 match the reference on exit status and printed result.

First gate, still matching:

- `mvp_ints.wasm` const, add, sub, eq, and neq print 42, 42, 42, 1, and 0.
- `div0` prints `trap` and exits 6.

Integer ops in `ints.wasm`:

- i32 mul, div_s, div_u, rem_s, rem_u, and, or, xor, shl, shr_s, shr_u, rotl, rotr, eqz, lt_s, and clz match.
- i32 div by zero, rem by zero, and `INT_MIN / -1` trap.
- i64 add, mul, div_s, shl, shr_s, lt_s, and eqz match.
- i64 div by zero traps.

Control in `control.wasm`:

- `nested` returns 7 from a branch out of an inner block.
- `counted` runs a loop and returns 10.
- `iff` takes the else arm and returns 4.
- `called` calls a second function and returns 42.
- `early` returns 9 from inside a block.

Refusals:

- `bad_br.wasm` branches to a label that does not exist. Both exit 4.
- `bad_type.wasm` feeds i64 values to `i32.add`. Both exit 4.

No trap or refusal disagreed with the reference.

Floats, memory, and tables are still outside this gate. A step budget of 1000000 stops a runaway loop. The suite loops finish well inside that budget.

Compiler refusals during the build were stated rules: a 64-bit literal cannot spell 2^63, `move` needs a named place, and a narrowing conversion needs `=>!`. None of those was a compiler bug. The port uses no `wild`.
