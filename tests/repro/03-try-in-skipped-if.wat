(module
  (func $g (param i32) (result i32)
    (if (result i32) (local.get 0)
      (then (try (do) (catch_all)) (i32.const 1))
      (else (i32.const 2))))
  (func (export "f0") (result i32) (call $g (i32.const 0)))
  (func (export "f1") (result i32) (call $g (i32.const 1))))
