;; D7 (MEDIUM, valid refused; widens finding 7): table.init into table 1.
;; wasmtime 28: 2
(module (table $a 1 funcref) (table $b 1 funcref)
  (elem $e func $g) (func $g (result i32) i32.const 2)
  (type $t (func (result i32)))
  (func (export "f") (result i32) i32.const 0 i32.const 0 i32.const 1 table.init $b $e
    i32.const 0 call_indirect $b (type $t)))
