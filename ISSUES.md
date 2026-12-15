# WebAssembly issues

> **A dated working record, kept as history (Grok's build notes, 2026-12-12; not updated since).** For the current state, see the README's [Known issues](README.md#known-issues). Paths under `.tools/` were Grok's local tool folder, and `output/` was an early run log; neither is in this repository.

GC is in and runs only with `--post`. Struct and array types, `struct.new`, `struct.get`, `array.new`, `array.get`, `ref.test`, and `ref.cast` are implemented. A cast that fails traps. Wasm 1.0 mode rejects a GC module with exit 4. The converted official GC files pass 720 commands, fail 0, skip 0. The call-depth limit is 200, so a recursive call that passes that depth reports exhaustion before the host stack overflows. The 73 Wasm 1.0 files, the 105 local cases, the five text samples, the past-1.0 files, the multi-value and reference slice, the SIMD suite, and the exception files stay green. No compiler bug appeared. The port uses no `wild`.

Exceptions are in and run only with `--post`. Tags, `try`, `catch`, `throw`, and `rethrow` are implemented for the legacy proposal, including `catch_all` and `delegate`. An unhandled throw traps. Wasm 1.0 mode rejects the tag section, tag imports, and the exception opcodes. The converted legacy files pass 84 checked commands, fail 0, skip 0: `throw` 10, `rethrow` 15, `try_catch` 37, `try_delegate` 22. The text parser does not read exception syntax. The 73 Wasm 1.0 files, the 105 local cases, the five text samples, the past-1.0 files, the multi-value and reference slice, and the SIMD suite stay green. GC is not started. No compiler bug appeared.

SIMD (`v128`) is in and runs only with `--post`. The converted official SIMD files pass 25514 commands, fail 0, skip 0. The run includes a lane extract, a shuffle, and a v128 load and store. Wasm 1.0 mode still rejects a v128 module. The 73 Wasm 1.0 files, the 105 local cases, the five text samples, the past-1.0 files, and the multi-value and reference slice stay green. Exceptions and GC are not started. No compiler bug appeared.

The 105 local cases in `output/runs.txt` still match `.tools/wasm_ref`.

Multi-value results and `funcref`/`externref` instructions stay in. Wasm 1.0 mode is the default, and `run_core.py` turns it on with `--wasm1`. Under that mode the five earlier failures are rejected again: `func.wast` lines 493 and 497, `type.wast` lines 53 and 57, and `imports.wast` line 318. `--post` turns the mode off. With it, the converted slice still passes 1403 commands and the past-1.0 files still pass 6412. The 73 Wasm 1.0 files pass 18480 commands. No compiler bug appeared.

The recorded suite covers the remaining float ops in `float2.wasm`, the funcref table and element segment in `table.wasm`, and the start function in `start.wasm`. An indirect type mismatch traps, which is what Wasm 1.0 and the reference do.

The bounded official core slice is in `output/runs.txt`. All 22 selected files pass. Text-only malformed modules are skipped and named in `NOTES.md`. No official command that the binary interpreter loaded failed.

The remaining Wasm 1.0 core files also pass. 73 files, 18050 commands passed, 0 failed, 430 text-only commands skipped. The skip lines are in `output/runs.txt`. The 105 local cases still match. No compiler bug appeared.

The interpreter has a text parser. The five valid `.wat` samples in `samples/text` compile and run, and each result matches the `wat2wasm` binary through the same interpreter. The 430 official text commands are rejected by that parser with exit 4. They are not counted as passed because `wat2wasm` rejected them. The 73 files still pass 18480 commands, fail 0, and skip 0. The 105 local cases still match. Sign-extension, saturating float-to-int, and bulk memory still pass on the `wg-2.0` files named in `NOTES.md`: 6412 commands, 0 failed, 0 skipped. The parser still does not read imports, float literals, or a named export index. A closed label stays on the label stack. SIMD, GC, exceptions, and the reference-type instructions outside `bulk.wast` are still out. No compiler bug appeared.
