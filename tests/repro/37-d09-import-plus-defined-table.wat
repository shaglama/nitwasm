;; D9 (MEDIUM, valid refused): an imported table plus a defined table.
;; Run with --store (spectest provides "table"); wasm-tools: valid.
(module (import "spectest" "table" (table 10 funcref)) (table 1 funcref)
  (func (export "f") (result i32) i32.const 1))
