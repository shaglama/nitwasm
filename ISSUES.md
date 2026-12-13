# WebAssembly issues

No case in `output/runs.txt` disagrees with `.tools/wasm_ref`.

The recorded suite covers the remaining float ops in `float2.wasm`, the funcref table and element segment in `table.wasm`, and the start function in `start.wasm`. An indirect type mismatch traps, which is what Wasm 1.0 and the reference do.

The bounded official core slice is in `output/runs.txt`. All 22 selected files pass. Text-only malformed modules are skipped and named in `NOTES.md`. No official command that the binary interpreter loaded failed.

The remaining Wasm 1.0 core files also pass. 73 files, 18050 commands passed, 0 failed, 430 text-only commands skipped. The skip lines are in `output/runs.txt`. The 105 local cases still match. No compiler bug appeared.

The text commands now run through `wat2wasm`. All 430 are rejected by that tool and counted as malformed only after that rejection. The interpreter has no text parser. The 73 files now pass 18480 commands, fail 0, and skip 0. Sign-extension, saturating float-to-int, and bulk memory pass on the `wg-2.0` files named in `NOTES.md`: 6412 commands, 0 failed, 0 skipped. SIMD, GC, exceptions, and the reference-type instructions outside `bulk.wast` are still out. No compiler bug appeared.
