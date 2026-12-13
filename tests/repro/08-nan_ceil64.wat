(module (func (export "f") (result i64) (i64.and (i64.reinterpret_f64 (f64.nearest (f64.reinterpret_i64 (i64.const 0x7ff0000000000001)))) (i64.const 0x0008000000000000))))
