# WebAssembly issues

No case in `output/runs.txt` disagrees with `.tools/wasm_ref`.

The float slice covers const, add, mul, div, comparisons used by the sample, sqrt, negation of zero, one conversion each way, trunc, float load and store, promote, demote, and reinterpret. min, max, ceil, floor, nearest, unsigned truncation, and the i64 float conversions are not in the recorded suite yet.

Tables are not started.
