;; D13 (LOW): a data segment past memory end. Simple mode traps (exit 6), as the
;; spec says for 2.0; the store's "try" reports "bad" instead of "trap".
(module (memory 0) (data (i32.const 1) "x") (func (export "f") (result i32) i32.const 1))
