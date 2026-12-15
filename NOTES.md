# WebAssembly notes

> **A dated working record, kept as history (Grok's build notes, 2026-12-12; not updated since).** For the current state, see the README's [Known issues](README.md#known-issues). Paths under `.tools/` were Grok's local tool folder, and `output/` was an early run log; neither is in this repository.

GC is in, and it runs only with `--post`. Struct and array types decode. `struct.new`, `struct.get`, `array.new`, and `array.get` run. `ref.test` returns 0 or 1. `ref.cast` traps when the cast fails. Wasm 1.0 mode and the default mode reject a GC module with exit 4. The same module loads with `--post`. `struct.0.wasm` is the module used for that check.

The official GC files were converted into `/tmp/wasm-gc`. `run_core.py --post --root /tmp/wasm-gc` passes every converted file: `array` 48, `array_copy` 42, `array_fill` 29, `array_init_data` 45, `array_init_elem` 33, `array_new_data` 24, `array_new_elem` 19, `binary-gc` 1, `br_on_cast` 38, `br_on_cast_fail` 38, `extern` 21, `i31` 65, `ref_cast` 52, `ref_eq` 88, `ref_test` 73, `struct` 25, and `type-subtyping` 79. That is 17 files, 720 commands, fail 0, skip 0.

A failed cast traps. The call-depth limit is 200. A deeper recursive call reports exhaustion. The earlier limit of 256 overflowed the host stack after the GC call frame grew, and the factorial exhaustion case then exited 98 instead of printing `exhaust`.

The 73 Wasm 1.0 files still pass 18480 commands with `--wasm1`. The 105 local cases still match. The five text samples still match. The past-1.0 files still pass 6412 commands with `--post`. The multi-value and reference slice still passes 1403 commands with `--post`. The SIMD files still pass 25514 commands. The exception files still pass 84 commands. No compiler bug appeared. The port still uses no `wild`.

Landed features are Wasm 1.0, the text parser, sign-extension, saturating float-to-int, bulk memory and bulk tables, multi-value, `funcref` and `externref`, `table.grow`, `table.size`, SIMD, exceptions, and GC. Still out: threads. The text parser still does not read SIMD, exception, or GC syntax.

Exceptions are in, and they run only with `--post`. The legacy proposal is the one this turn implements: a tag, `try`, `catch`, `catch_all`, `delegate`, `throw`, and `rethrow`. A throw with no handler traps. Wasm 1.0 mode rejects a tag section, a tag import, and the exception opcodes. `throw.0.wasm` exits 4 under `--wasm1` and under the default mode. The same module loads with `--post`. `throw-if i32 10` prints `trap`.

The official legacy files were converted with `wast2json --enable-exceptions --enable-tail-call` into `/tmp/wasm-eh`. `run_core.py --post --root /tmp/wasm-eh` treats `assert_exception` as a trap, because an unhandled throw traps. The runner counts assertions and not the module or register commands. `throw` passes 10, `rethrow` passes 15, `try_catch` passes 37, and `try_delegate` passes 22. Fail 0. Skip 0. The JSON command counts are 11, 16, 41, and 23. `try_catch` uses the store, because the later modules import a tag and a function from the registered module.

The text parser still does not read exception syntax. The checked commands are the converted binaries.

The 73 Wasm 1.0 files still pass 18480 commands with `--wasm1`. The 105 local cases still match. The five text samples still match. The past-1.0 files still pass 6412 commands with `--post`. The multi-value and reference slice still passes 1403 commands with `--post`. The SIMD files still pass 25514 commands. GC is not started. No compiler bug appeared. The port still uses no `wild`.

SIMD (`v128`) is in, and it runs only with `--post`. A v128 module exits 4 under `--wasm1`. The converted official SIMD files under `/tmp/wasm-simd` pass 25514 commands, fail 0, skip 0. `simd_lane` passes 463 and includes extract, replace, shuffle, and swizzle. `simd_load` passes 25 and `simd_store` passes 26. `simd_linking.wast` converts to a module, a register, and a second module, with no assertions, so that file checks 0 commands. The 73 Wasm 1.0 files still pass 18480 commands with `--wasm1`. The 105 local cases still match. The five text samples still match. The past-1.0 files still pass 6412 commands with `--post`. The multi-value and reference slice still passes 1403 commands with `--post`. Exceptions and GC are not started. No compiler bug appeared. The port still uses no `wild`.

Multi-value and the Wasm 1.0-adjacent reference instructions are in. A function and a block can return more than one value. A function body that leaves the wrong number of results is rejected, and a block that declares two results and yields one is rejected. `funcref` and `externref` values, `ref.null`, `ref.is_null`, `ref.func`, `table.get`, and `table.set` run. Typed function references, SIMD, GC, and exceptions are not in this turn.

Converted `wg-2.0` files, run with `wast2json` 1.0.36 output under `/tmp/wasm-mv`, all pass: `ref_null` 2, `ref_is_null` 15, `ref_func` 13, `table_get` 15, `table_set` 25, `func` 168, `block` 222, `call` 90, `if` 240, `br` 96, `loop` 119, `call_indirect` 169, `select` 146, and `return` 83. That is 1403 commands, 0 failed, 0 skipped.

Checked traps: `call_indirect` of a null table entry traps. `table.get` past the table traps. `table.get` of a null slot returns a null `funcref`. The converted `table_get` file expects that null result, and a local module printed `funcref null` for the empty slot and `trap` for the null call.

The 105 local cases still match the reference. The five text samples still match the `wat2wasm` binaries. The past-1.0 files still pass 6412 commands, fail 0, skip 0.

The interpreter defaults to Wasm 1.0. `--wasm1` turns that mode on, and `--post` turns it off. In Wasm 1.0 mode a type with more than one result is rejected, and a table section with more than one table is rejected. With `--post`, multiple results and multiple tables stay accepted.

`run_core.py` passes `--wasm1`. The past-1.0 run is `run_core.py --post --root` with the converted folder. Under Wasm 1.0, `func.wast` lines 493 and 497, `type.wast` lines 53 and 57, and `imports.wast` line 318 are rejected again. The same modules load with `--post`.

The Wasm 1.0 rerun is green: 73 files, 18480 commands passed, 0 failed, 0 skipped. The 105 local cases still match. The five text samples still match. The past-1.0 files pass 6412 commands with `--post`. The multi-value and reference slice passes 1403 commands with `--post`. No compiler bug appeared. The port still uses no `wild`.

Reference for this turn: `.tools/wasm_ref`, built from `wasm_ref.c`. Integer modules come from `.tools/wasm_suite`. Memory and global modules come from `.tools/wasm_mem`. The first float module comes from `.tools/wasm_float`. The remaining float module and the table module come from `.tools/wasm_more`. The start-function modules come from `.tools/wasm_start`.

`output/runs.txt` has 105 cases. All 105 match the reference on exit status and printed result.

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

Remaining floats in `float2.wasm`:

- f32 min of 1 and 2 prints `f32 3f800000`.
- f32 min of -0 and +0 prints `f32 80000000`. f32 max of those zeros prints `f32 00000000`.
- f32 min of the NaN `7fc00001` and 1 prints that NaN, `f32 7fc00001`.
- f32 ceil of 1.2 prints `f32 40000000`. f32 floor of 1.2 prints `f32 3f800000`.
- f32 nearest of 1.5 prints `f32 40000000`. nearest of 2.5 prints `f32 40000000`.
- f32 nearest of 0.5 prints `f32 00000000`. nearest of -0.5 prints `f32 80000000`. nearest of -0.25 prints `f32 80000000`.
- unsigned trunc of f32 3.9 prints 3. unsigned trunc of -0.5 prints 0. unsigned trunc of -1 traps. unsigned trunc of a NaN traps.
- signed and unsigned i64 trunc of f32 3.9 both print 3. signed i64 trunc of f64 2^63 traps.
- converting i64 -3 to f32 prints `f32 c0400000`. converting unsigned i64 -1 to f64 prints `f64 43f0000000000000`.
- f64 min of -0 and +0 prints `f64 8000000000000000`. f64 nearest of 1.5 prints `f64 4000000000000000`.

Tables in `table.wasm`. The module has one funcref table of length 3. An element segment initializes slot 0 to the function that returns 7 and slot 1 to the function that returns i64 9.

- `seven` prints 7.
- `call0` calls slot 0 through type `() -> i32` and prints 7.
- `uninit` calls slot 2, which the element segment leaves empty. Both print `trap` and exit 6.
- `oob` calls slot 3. Both print `trap` and exit 6.
- `mismatch` calls slot 1 through type `() -> i32`. Wasm 1.0 traps on that type mismatch. The reference traps. Both print `trap` and exit 6.

Start functions:

- `start.wasm` runs a start function that sets a mutable global to 7. The export `ready` then prints 7.
- `start_trap.wasm` has a start function that executes `unreachable`. Instantiation traps before the export runs. Both print `trap` and exit 6.
- `bad_start.wasm` names a start function whose type is `() -> i32`. Both exit 4.

Text format and the next official features:

The interpreter now has a Wasm text parser in `text.npk`. A file that starts with `(` after whitespace and comments is compiled to the binary form the decoder already runs. A file that starts with the binary magic stays on the binary path. An empty file is not treated as text.

Valid text cases, each run as text and then as the `wat2wasm` binary through the same interpreter:

- `samples/text/arith.wat` exports `add`. The function has two parameters and one local, and it does i32 addition. `add 20 21` prints `i32 42`.
- `samples/text/loop.wat` exports `sum`. The function has a local and a loop with `br_if`. `sum 5` prints `i32 15`.
- `samples/text/iff.wat` exports `pick`. The function uses `if (result i32)`. `pick 1` prints `i32 7`. `pick 0` prints `i32 3`.
- `samples/text/mem.wat` declares a memory and exports `storeload`, which stores and loads an i32. `storeload 305419896` prints `i32 305419896`.
- `samples/text/folded.wat` exports `add` written as `(i32.add (local.get 0) (local.get 1))`. `add 20 22` prints `i32 42`.

Each of those text results matched the binary produced by `wat2wasm`. None failed.

The parser covers module fields `type`, `func`, `table`, `memory`, `global`, `export`, `start`, `elem`, and `data`, integer constants including the most negative i64, locals, the Wasm 1.0 integer and memory instructions, sign-extension opcodes, blocks, loops, `if`, branches, calls, and inline exports. It does not parse imports, float literals, `f32.const`, or `f64.const`. An `export` field reads a numeric index and does not resolve a `$name`. A label is pushed and is not removed when the matching `end` finishes, so a later numeric branch can see a depth that has already closed. SIMD, exceptions, and GC text are not parsed.

The 430 official text commands are `assert_malformed`. `run_core.py` now loads each of those `.wat` files with the interpreter parser. All 430 are rejected with exit 4. A pass there means the interpreter rejected that file. It does not mean `wat2wasm` rejected some other file. The 73 Wasm 1.0 files still pass 18480 commands, fail 0, and skip 0. The 105 local cases still match the reference.

After that set, the `wg-2.0` core files for the next features were run. Sign-extension operators are `i32.extend8_s`, `i32.extend16_s`, `i64.extend8_s`, `i64.extend16_s`, and `i64.extend32_s`. Saturating float-to-int is the eight `trunc_sat` operators. Bulk memory is passive and indexed data, `memory.init`, `data.drop`, `memory.copy`, and `memory.fill`. `bulk.wast` also uses the bulk table operators and the element forms those operators need, so `table.init`, `elem.drop`, `table.copy`, and passive or declarative element segments are in. A signed float-to-int whose truncated value is the minimum integer now succeeds. A data offset may name only an imported immutable global. An active data segment that does not fit traps at instantiation. The 1.0 runner treats that trap as the unlinkable outcome those files already recorded.

These `wg-2.0` files pass with no failures and no skips: `i32` 459, `i64` 415, `conversions` 618, `binary-leb128` 58, `memory_copy` 4417, `memory_fill` 89, `memory_init` 216, `bulk` 104, and `data` 36. That is 6412 commands.

Still out: SIMD, GC, exceptions, threads, and reference-type instructions that `bulk.wast` does not use. `table.get`, `table.set`, `table.grow`, `table.size`, and `ref.null`, `ref.func`, and `ref.is_null` as function-body instructions are not implemented. The other `wg-2.0` core files were not run.

Official Wasm 1.0 core tests, remaining files:

`run_core.py` now runs every converted `wg-1.0` core file that the first slice did not run, and it reruns the first 22 files. SIMD, GC, exceptions, reference types, and later proposals are not in this set. 73 files pass. 18050 commands passed. 0 failed. 430 commands were skipped because `wast2json` left them as text modules. The skip list, with source lines, is in `output/runs.txt`. The 105 local cases still match the reference.

The new skips are `address` 1, `align` 46, `const` 30, `func` 16, `imports` 16, `int_literals` 20, `load` 13, `store` 7, `token` 2, `type` 2, and `utf8-invalid-encoding` 176. The earlier 101 text skips are unchanged.

Interpreter fixes from the remaining files: reserved immediates are one byte, load and store alignment cannot exceed the natural alignment, signed and unsigned LEB unused bits are checked, custom section names must be UTF-8, a section must consume its declared size, duplicate exports and out-of-range export indexes are invalid, `copysign` runs, `br_if` keeps its branch value, unreachable code is checked with a polymorphic stack, and nested blocks start reachable. `exports.wast`, `imports.wast`, and `linking.wast` run in a store that keeps registered instances, shared memories, tables, and mutable globals. A failed instantiation does not write that shared state. A start trap still leaves the data and element writes.

The instruction budget is 20000000. A hit reports exhaustion.

Official Wasm 1.0 core tests, this slice:

The converter is `.tools/bin/wast2json` 1.0.36. The spec tests are tag `wg-1.0`. There is no `local.wast`, `global.wast`, or `table.wast` in that tag. The files used are `local_get.wast`, `local_set.wast`, `local_tee.wast`, `globals.wast`, and `call_indirect.wast` for tables. SIMD, GC, exceptions, reference types, and later proposals were not run.

`ports/wasm/run_core.py` runs the converted JSON. A command passes when the interpreter result matches the expected value, trap, or exhaustion. `nan:canonical` must be a quiet NaN with a zero payload. `nan:arithmetic` may be any NaN. Text modules that `wast2json` leaves as `.wat` are skipped, because this interpreter loads binary modules. Those skips are `block` 2, `loop` 2, `if` 10, `call_indirect` 11, and `float_literals` 76.

All 22 selected files pass. 7643 commands passed. 101 commands were skipped as text. The 105 local cases still match.

Interpreter fixes from those files: spectest imports, `br_table`, imported function indexes, call-stack exhaustion, script invokes with arguments, `return` and branch values, `select` stack shape, `if` result checks, `i32.wrap_i64`, negative zero from float conversion and from `ceil` and `trunc`, and `memory.grow` past 16 pages when the module declares no maximum. `elem.wast` shares one table across `module1`, `module2`, and `module3`. The shared-table commands match.

No trap or refusal disagreed with the reference.

A step budget of 1000000 stops a runaway loop. The suite loops finish well inside that budget.

Compiler refusals during the build were stated rules: `limit` cannot name a binding, a 64-bit literal cannot spell 2^63, a `never fails` float helper is called with `raw`, and `failsafe` must name `CastRange` once a float-to-integer cast can raise it. None of those was a compiler bug. The port uses no `wild`. Bit patterns are built from the float value. A NaN result of an arithmetic op is stored as one quiet NaN. min, max, ceil, floor, nearest, and trunc return the operand bits when that operand is already a NaN.

## Correction (2026-12-14, package R)

This file is the build log as it was written, turn by turn; the
statements in it are the state of the port at that turn, not
today. Where the log and the current documents disagree, the
current documents govern. In particular, the suite sources are
recorded: `tools/mksuites.sh` rebuilds every suite from the pins
in `tools/SUITES.md`, and the README's test table is the current
record. Feature state (tail calls run; the text reader's subset;
the costs and limits) is stated in README.md as of the December
2026 fix round.
