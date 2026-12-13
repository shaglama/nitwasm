(module (func (export "f") (result i32) (block (result i32) (block $outer (result i32) (block $inner) (br $outer (i32.const 1))) (i32.const 2) (i32.add))))
