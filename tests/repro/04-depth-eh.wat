;; Finding 4: the call depth limit (200 nested calls) is checked by recursing to it, with the leaf
;; doing the heaviest work of its kind, so a change that grows the interpreter's frame enough to
;; overflow the host stack before the limit fails here instead of in the field.
(module
  (tag $e (param i32))
  (func $r (param i32) (result i32)
    (if (result i32) (i32.eqz (local.get 0))
      (then (call $leaf))
      (else (i32.add (i32.const 1) (call $r (i32.sub (local.get 0) (i32.const 1)))))))
  ;; The leaf throws, and the handler in f unwinds all 200 frames above it.
  (func $leaf (result i32)
    (try (do (throw $e (i32.const 5))) (catch_all))
    (throw $e (i32.const 6)))
  (func (export "f") (result i32)
    (try (result i32) (do (call $r (i32.const 198)))
      (catch $e (i32.add (i32.const 100))))))
