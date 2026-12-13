;; D5b (MEDIUM, valid refused): table.size in unreachable code pushes nothing.
(module (table 1 funcref)
  (func (export "f") unreachable i64.const 0 table.size 0 f32.convert_i32_s drop drop))
