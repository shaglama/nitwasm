;; Finding 20 (Duet, D1): a mutable v128 global and one initialised by global.get of
;; another v128 global keep their 128-bit initial values.
(module
  (global $a v128 (v128.const i32x4 0x49cffb52 0xba6781f5 0x357c4237 0xa3f994c8))
  (global $m (mut v128) (v128.const i16x8 1 2 3 4 5 6 7 8))
  (global $c v128 (global.get $a))
  (func (export "imm") (result i32) (i16x8.extract_lane_s 6 (global.get $a)))
  (func (export "mut") (result i32) (i16x8.extract_lane_s 2 (global.get $m)))
  (func (export "set") (result i32)
    (global.set $m (v128.const i16x8 0 0 0 0 0 0 0 99)) (i16x8.extract_lane_s 7 (global.get $m)))
  (func (export "copy") (result i32) (i32x4.extract_lane 3 (global.get $c))))
