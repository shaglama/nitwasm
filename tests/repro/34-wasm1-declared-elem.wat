(module
  (func $a (result i32) i32.const 9)
  (elem declare func $a)
  (func (export "f") (result i32) i32.const 5))
