(module
  (func (export "add") (param i32 i32) (result i32)
    (local i32)
    local.get 0
    local.get 1
    i32.add
    local.set 2
    local.get 2
    i32.const 1
    i32.add)
)
