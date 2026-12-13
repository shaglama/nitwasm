;; Findings 28 and 29 (Duet, D1): both paths of br_on_null and br_on_non_null, with an
;; extra value carried to the label and the reference's own value checked after it, and
;; ref.as_non_null on null traps. Assembled with `wasm-tools parse` (wabt 1.0.36 can't).
(module
  (func (export "null_taken") (result i32)
    (block $l (result i32) (i32.const 7) (ref.null i31) (br_on_null $l) (drop) (drop) (i32.const 1)))
  (func (export "null_fallthrough") (result i32)
    (block $l (result i32) (i32.const 7) (ref.i31 (i32.const 40)) (br_on_null $l) (i31.get_s) (i32.add)))
  (func (export "nonnull_taken") (result i32)
    (block $l (result i32 (ref i31)) (i32.const 2) (ref.i31 (i32.const 40)) (br_on_non_null $l) (drop) (return (i32.const 9)))
    (i31.get_s) (i32.add))
  (func (export "nonnull_fallthrough") (result i32)
    (block $l (result i32 (ref i31)) (i32.const 2) (ref.null i31) (br_on_non_null $l) (return (i32.const 6)))
    (drop) (drop) (i32.const 0))
  (func (export "as_non_null") (result i32)
    (i31.get_u (ref.as_non_null (ref.i31 (i32.const 8)))))
  (func (export "as_non_null_null") (result i32)
    (i31.get_u (ref.as_non_null (ref.null i31)))))
