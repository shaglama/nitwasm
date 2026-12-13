;; D5a (MEDIUM, valid refused; affects Wasm 1.0): untyped select in unreachable
;; code with unknown operands is typed i32. wasm-tools: valid (also --features wasm1).
(module (func (export "f") (result f32) unreachable select))
