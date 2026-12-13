(module (table $a 1 funcref) (table $t 0 externref)
  (func (export "go") (result i32) (drop (table.grow $t (ref.null extern) (i32.const 2))) (table.size $t)))
