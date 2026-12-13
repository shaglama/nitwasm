# WebAssembly issues

No case in `output/runs.txt` disagrees with `.tools/wasm_ref`.

The recorded suite covers the remaining float ops in `float2.wasm`, the funcref table and element segment in `table.wasm`, and the start function in `start.wasm`. An indirect type mismatch traps, which is what Wasm 1.0 and the reference do.

The bounded official core slice is in `output/runs.txt`. All 22 selected files pass. Text-only malformed modules are skipped and named in `NOTES.md`. No official command that the binary interpreter loaded failed. The rest of the official suite is not started.
