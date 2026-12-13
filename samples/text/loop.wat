(module
  (func (export "sum") (param i32) (result i32)
    (local i32)
    loop
      local.get 0
      local.get 1
      i32.add
      local.set 1
      local.get 0
      i32.const 1
      i32.sub
      local.set 0
      local.get 0
      br_if 0
    end
    local.get 1)
)
