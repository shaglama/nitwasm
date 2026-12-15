# WebAssembly 1.0 interpreter

> **A dated working record, kept as history (Grok's build notes, 2026-12-12; not updated since).** For the current state, see the README's [Known issues](README.md#known-issues). Paths under `.tools/` were Grok's local tool folder, and `output/` was an early run log; neither is in this repository.

Nitpick only. No C bridge. The host tool that emits test modules lives in `.tools` and is not linked into the interpreter.

Reference read for this plan: kanaka/wac at `.tools/wac-src`. The load step and the interpret step stay separate, as they do there. This interpreter does not copy wac's C.

## Scope

Wasm 1.0: `i32`, `i64`, `f32`, `f64`. No SIMD, no GC, no exceptions, no reference types.

This turn's gate is decode plus integer execution: `i32.const`, `i32.add`, `i32.sub`, `i32.eq`, and a `i32.div_s` trap on a zero divisor. Later turns add the rest of the spec.

## Modules

- `decode.npk` takes the bytes with a `move` parameter and owns them in the finished module. It checks the magic and the version, walks sections, and fills a `Module`.
- `exec.npk` borrows the decoded module and runs one exported function. The value stack is a `List<int64>` of `i32` bits for this gate.
- `wasm.npk` reads the file, calls decode, calls one export, and prints the result or the trap.

## Ownership

The file bytes are one `string`. Decode walks them with an index. A finished `Module` owns its type lists, function type indexes, export names, and code bodies. The executor does not keep a second copy of the bytes. Export lookup compares the requested name with the stored names and does not move them.

A `List<string>` of export names is moved in with `move`, the same rule the earlier ports use for owning list elements.

## Errors

Decode and execution return `Result`. Named errors:

- `BadWasm` for a module this gate refuses: bad magic, bad version, truncated section, bad LEB128, unknown opcode, missing export, or a section this gate does not run yet.
- `Trap` for a Wasm trap. This gate's trap is integer division by zero, and the signed overflow `i32.div_s` of `-2147483648 / -1`.
- `E9` for a host write or path fault, as in the other ports.

`main` turns those into exit statuses. It does not `fail`.

A custom section is skipped. A fixed-Huffman style "accept incomplete" shortcut is not part of this port.

## Wild

No `wild` and no raw pointer arithmetic. A compile failure that forces `wild` gets recorded in `ISSUES.md` and `NOTES.md`.

## First gate

`.tools/wasm_make` writes `samples/mvp_ints.wasm`. The interpreter prints:

- `const` → 42
- `add` → 42
- `sub` → 42
- `eq` → 1
- `neq` → 0
- `div0` → trap, exit 6

The runs go in `output/runs.txt`.

## Later

Memory, tables, globals, the rest of the numeric instructions, control flow, calls between functions, imports, and the floating-point instructions. Each of those is a later gate.
