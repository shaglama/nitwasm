;; Finding 4: the call depth limit (200 nested calls) is checked by recursing to it, with the leaf
;; doing the heaviest work of its kind, so a change that grows the interpreter's frame enough to
;; overflow the host stack before the limit fails here instead of in the field.
(module
  (memory 1)
  (table 1 funcref)
  (elem (i32.const 0) $leaf)
  (type $t (func (result i32)))
  (func $r (param i32) (result i32)
    (if (result i32) (i32.eqz (local.get 0))
      (then (call_indirect (type $t) (i32.const 0)))
      (else (i32.add (i32.const 1) (call $r (i32.sub (local.get 0) (i32.const 1)))))))
  (func $leaf (result i32)
    (i32.store (i32.const 65532) (i32.const 40))
    (drop (memory.grow (i32.const 1)))
    (i32.add (i32.load (i32.const 65532)) (memory.size)))
  ;; f is call 1 and r(198) to r(0) are calls 2 to 200; the leaf is call 201, the deepest allowed.
  (func (export "f") (result i32) (call $r (i32.const 198))))
