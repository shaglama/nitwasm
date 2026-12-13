;; D5f (finding 35, Duet, D1): br_table in unreachable code whose labels have different
;; types is valid under the 2.0 rules (the unknown operand fits both).
(module
  (func (export "f") (result i32)
    (drop (block (result f32) (drop (block (result i32) unreachable (br_table 0 1 (i32.const 0)))) (f32.const 0)))
    (i32.const 5)))
