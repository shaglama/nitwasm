;; D1 (HIGH, crash exit 92 at load): branch to a loop whose block type is a type
;; index with params, when that type is the last entry of the type section.
;; wasmtime 28: 3
(module
  (type $u (func (result i64)))
  (type $t (func (param i64 i64) (result i64)))
  (func (export "f") (type $u)
    i64.const 1
    i64.const 2
    loop (type $t) (param i64 i64) (result i64)
      i32.const 0
      br_if 0
      i64.add
    end))
