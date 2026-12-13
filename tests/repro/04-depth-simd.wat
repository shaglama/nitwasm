;; Finding 4: the call depth limit (200 nested calls) is checked by recursing to it, with the leaf
;; doing the heaviest work of its kind, so a change that grows the interpreter's frame enough to
;; overflow the host stack before the limit fails here instead of in the field.
(module
  (func $r (param i32) (result i32)
    (if (result i32) (i32.eqz (local.get 0))
      (then (call $leaf))
      (else (i32.add (i32.const 1) (call $r (i32.sub (local.get 0) (i32.const 1)))))))
  (func $leaf (result i32)
    (i32x4.extract_lane 0
      (i32x4.add
        (i32x4.mul (i32x4.splat (i32.const 3)) (i32x4.splat (i32.const 5)))
        (i32x4.trunc_sat_f64x2_s_zero (f64x2.sqrt (f64x2.splat (f64.const 16)))))))
  (func (export "f") (result i32) (call $r (i32.const 198))))
