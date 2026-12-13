;; Finding 4: the call depth limit (200 nested calls) is checked by recursing to it, with the leaf
;; doing the heaviest work of its kind, so a change that grows the interpreter's frame enough to
;; overflow the host stack before the limit fails here instead of in the field.
(module
  (type $s (struct (field i32) (field (ref null $s))))
  (type $a (array (mut i32)))
  (func $r (param i32) (result i32)
    (if (result i32) (i32.eqz (local.get 0))
      (then (call $leaf))
      (else (i32.add (i32.const 1) (call $r (i32.sub (local.get 0) (i32.const 1)))))))
  (func $leaf (result i32) (local $x (ref null $a))
    (local.set $x (array.new $a (i32.const 7) (i32.const 1000)))
    (array.set $a (local.get $x) (i32.const 999) (i32.const 9))
    (i32.add
      (array.get $a (local.get $x) (i32.const 999))
      (struct.get $s 0 (struct.new $s (i32.const 3) (struct.new $s (i32.const 1) (ref.null $s))))))
  (func (export "f") (result i32) (call $r (i32.const 198))))
