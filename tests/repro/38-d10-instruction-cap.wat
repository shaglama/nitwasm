;; D10 (MEDIUM): hidden 20,000,000-instruction budget per call. 5M iterations of
;; a 6-instruction loop body. wasmtime 28: 5000000. Interpreter: "bad wasm" exit 4
;; after ~3.7 s (simple mode); "exhaust" in --script.
(module (func (export "f") (result i32) (local i32)
  loop
    local.get 0 i32.const 1 i32.add local.tee 0
    i32.const 5000000 i32.lt_u br_if 0
  end local.get 0))
