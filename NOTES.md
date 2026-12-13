# WebAssembly notes

First gate. The module is `samples/mvp_ints.wasm`, written by `.tools/wasm_make`.

Reference read: `.tools/wac-src`. The interpreter is Nitpick. It does not call wac.

From `output/runs.txt`:

- `const` printed 42 and exited 0.
- `add` printed 42 and exited 0.
- `sub` printed 42 and exited 0.
- `eq` printed 1 and exited 0.
- `neq` printed 0 and exited 0.
- `div0` printed `trap` and exited 6.
- A missing export and a file with bad magic both exited 4.

The module has a custom `name` section, which decode skips. Sections this gate does not run yet are refused.

`result` and `stack` cannot name a binding. The type field is `ret`, and the value stack is `vals`. That is a stated rule, not a compiler bug.
