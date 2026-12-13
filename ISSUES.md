# WebAssembly issues

No case in `output/runs.txt` disagrees with `.tools/wasm_ref`.

The recorded suite covers the remaining float ops in `float2.wasm`, the funcref table and element segment in `table.wasm`, and the start function in `start.wasm`. An indirect type mismatch traps, which is what Wasm 1.0 and the reference do. The full official `.wast` suite is not started.
