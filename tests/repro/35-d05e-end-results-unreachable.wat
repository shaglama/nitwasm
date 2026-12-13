;; D5e (MEDIUM, valid refused): at `end` in unreachable code, results are
;; compared bottom-aligned, so a known top value is matched to the wrong result.
(module (func (export "f") (result i32 f32) unreachable f32.const 0))
