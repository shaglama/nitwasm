;; D5c (MEDIUM, valid refused): local.tee needs an exact type match; local.set
;; accepts the same value. (ref $f) <: funcref.
(module (elem declare func 0)
  (func (export "f") (local funcref) ref.func 0 local.tee 0 drop))
