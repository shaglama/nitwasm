;; D11 (MEDIUM, resource): table.grow by 0xFFFFFFF0 on a table with no maximum.
;; Spec allows failure (-1); wasmtime 28 returns -1 at once. Interpreter tries to
;; commit it: exit 94 after ~15 s at ~8.4 GB peak RSS.
(module (table 0 funcref)
  (func (export "f") (result i32) ref.null func i32.const 0xFFFFFFF0 table.grow 0))
