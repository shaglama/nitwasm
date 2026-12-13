;; D3b (HIGH, accepts invalid): table.init from an externref segment into a funcref table.
;; spec table-sub.wast l.13 (assert_invalid).
(module (table 1 funcref) (elem externref)
  (func (export "f") (result i32) i32.const 0 i32.const 0 i32.const 0 table.init 0 0 i32.const 1))
