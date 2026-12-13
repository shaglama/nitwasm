(module (func (export "f") (result i32) (i32.and (i32x4.extract_lane 0 (f32x4.ceil (i32x4.splat (i32.const 0x7f800001)))) (i32.const 0x00400000))))
