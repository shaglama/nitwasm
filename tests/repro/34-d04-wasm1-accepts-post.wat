;; D4 (scope, see report): --wasm1 accepts post-1.0 features that
;; `wasm-tools validate --features wasm1` rejects. Each export uses one feature.
(module
  (memory 1)
  (func (export "signext") (result i32) i32.const 255 i32.extend8_s)
  (func (export "satconv") (result i32) f32.const 1e10 i32.trunc_sat_f32_s)
  (func (export "fill") (result i32) i32.const 0 i32.const 7 i32.const 4 memory.fill i32.const 0 i32.load8_u)
  (func (export "blockparam") (result i32) i32.const 5 block (param i32) (result i32) end))
