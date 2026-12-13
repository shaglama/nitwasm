# WebAssembly notes

Reference for this turn: `.tools/wasm_ref`, built from `wasm_ref.c`. Integer modules come from `.tools/wasm_suite`. Memory and global modules come from `.tools/wasm_mem`. The float module comes from `.tools/wasm_float`.

`output/runs.txt` has 75 cases. All 75 match the reference on exit status and printed result.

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

Memory in `mem.wasm` and `mem64.wasm`:

- i32 store then load round-trips 305419896.
- signed i32 load8 of 255 prints -1. unsigned load8 prints 255.
- signed i32 load16 of 33023 prints -32513. unsigned load16 prints 33023.
- an offset of 4 loads 42.
- a load and a store past the end of memory trap.
- `memory.size` of the one-page module prints 1. `memory.grow` by one page returns the previous size 1.
- a data segment at offset 8 loads byte 171.
- i64 store then load round-trips 4294967298.
- i64 load8_s of 255 prints -1. i64 load32_u of 4294967295 prints 4294967295.
- `cross` stores i32 16909060 at address 65534, crossing the page boundary, and the load returns the same value.

Globals in `glob.wasm`:

- the immutable global prints 7.
- the mutable global is set to 9 and then prints 9.
- `bad_global.wasm` sets an immutable global. Both the interpreter and the reference exit 4 at validation.

Floats in `float.wasm`. Float results print as hex bits so the bit pattern is the comparison. Integer results stay decimal.

- f32 add of 1.5 and 2.25 prints `f32 40700000`.
- f32 mul of 1.5 and 2 prints `f32 40400000`.
- f32 div of 1 and 4 prints `f32 3e800000`.
- f32 eq of 1 and 1 prints 1. f32 lt of 1 and 2 prints 1.
- f32 ne of a NaN and itself prints 1.
- f32 sqrt of 4 prints `f32 40000000`.
- f32 neg of +0 prints `f32 80000000`.
- converting i32 3 to f32 prints `f32 40400000`.
- truncating f32 3.9 toward zero prints 3. truncating a NaN traps.
- f32 store then load of 1.5 prints `f32 3fc00000`.
- f64 add of 1.5 and 2.25 prints `f64 400e000000000000`.
- promoting f32 1.5 prints `f64 3ff8000000000000`. demoting that f64 prints `f32 3fc00000`.
- reinterpreting f32 1.0 as i32 prints 1065353216.
- an immutable f32 global initialized to 1.5 prints `f32 3fc00000`.

No trap or refusal disagreed with the reference.

Tables are still outside this gate. A step budget of 1000000 stops a runaway loop. The suite loops finish well inside that budget.

Compiler refusals during the build were stated rules: `limit` cannot name a binding, a 64-bit literal cannot spell 2^63, a `never fails` float helper is called with `raw`, and `failsafe` must name `CastRange` once a float-to-integer cast can raise it. None of those was a compiler bug. The port uses no `wild`. Bit patterns are built from the float value. A NaN result is stored as one quiet NaN, and the recorded float cases do not return a NaN payload.
