(module (func (export "f") (result i32) (i32.and (i32.reinterpret_f32 (f32.min (f32.reinterpret_i32 (i32.const 0x7f800001)) (f32.const 1.0))) (i32.const 0x00400000))))
