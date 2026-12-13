;; D3 (HIGH, accepts invalid): funcref segment into an externref table.
;; wasm-tools validate: type mismatch. spec elem.wast l.618-637 (assert_invalid).
(module (table 1 externref) (elem (i32.const 0) func 0) (func (export "f") (result i32) i32.const 1))
