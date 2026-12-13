;; D5d (MEDIUM, valid refused): block params not pushed when the block is entered
;; in unreachable code.
(module (type $p (func (param i32)))
  (func (export "f") unreachable block (type $p) drop end))
