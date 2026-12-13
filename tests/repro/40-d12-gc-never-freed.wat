;; D12 (MEDIUM, resource): GC heap only grows. 2000 x array.new of 65536 i64,
;; each dropped at once. Run with --post. ~1 GB peak RSS; 20k iterations exit 94
;; under `ulimit -v 4000000`.
(module (type $a (array (mut i64)))
  (func (export "f") (param $n i32) (result i32) (local $i i32)
    block loop
      local.get $i local.get $n i32.ge_u br_if 1
      i64.const 0 i32.const 65536 array.new $a drop
      local.get $i i32.const 1 i32.add local.set $i br 0
    end end local.get $i))
