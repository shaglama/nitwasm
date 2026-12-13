# nitwasm

**A WebAssembly interpreter written in [Nitpick](https://github.com/alternative-intelligence-cp/nitpick), a young systems language built around safety checks.**

> **Status: under review, not finished.** The first review round is running now. Known bugs are listed in [Known issues](#known-issues). Don't rely on it for anything yet.

nitwasm decodes, validates and runs WebAssembly binary modules, and reads a subset of the text format. It's about 12,000 lines of Nitpick, with no C bridge and no `wild` (Nitpick's unchecked escape).

## What it runs

| Mode | Features |
|---|---|
| default (`--wasm1`) | WebAssembly 1.0 |
| `--post` | 1.0 plus sign-extension, saturating float-to-int, bulk memory and tables, multi-value, `funcref`/`externref`, SIMD (`v128`), the **legacy** exception proposal (`try`/`catch`/`delegate`/`rethrow`) and GC |

**Not yet:**
- Wasm 3.0's `try_table`/`exnref` exceptions, tail calls, memory64, multi-memory, typed function references, relaxed SIMD and threads.
- The text parser doesn't read imports, float literals, a named export index, or SIMD, exception or GC syntax.

## Test results so far

Official spec tests converted with wabt's `wast2json`, run on an independent build (compiler commit `df875329`, `-O2`):

| Suite | Files | Passed | Failed |
|---|---:|---:|---:|
| Wasm 1.0 core | 73 | 18,480 | 0 |
| Multi-value and reference types (part) | 14 | 1,403 | 0 |
| SIMD | 58 | 25,514 | 0 |
| Exceptions (legacy) | 4 | 84 | 0 |
| GC | 17 | 720 | 0 |

6,000 randomly corrupted modules gave no crash, hang or internal error.

These numbers are not the whole picture: the wg-2.0 table, element, linking and import files **fail** (see below). A script that rebuilds every suite from pinned sources is part of the current work.

## Known issues

- `table.grow` on any table other than the first reports success but doesn't grow.
- An element segment containing `ref.null` is refused.
- `table.copy` between two different tables is refused.
- `memory.grow` commits real memory at once: a one-page module can make the process take 4 GB.
- Deeply nested blocks validate in quadratic time.
- The call-depth limit is a fixed count (200), not tied to stack use.

## Build

Building needs Nitpick's compiler and runtime (`npkc`, `npkrt.o`) and LLVM 20 (`llc-20`, `ld.lld-20`). The current sources expect a Nitpick checkout three directories up. A self-contained build script is on the list.

```sh
npkc wasm.npk -o wasm.ll
llc-20 -O2 -filetype=obj -relocation-model=static wasm.ll -o wasm.o
ld.lld-20 -static -o wasm wasm.o npkrt.o
./wasm [--wasm1|--post] module.wasm export_name
```

The exit codes are 0 (ran), 4 (refused), 6 (trap) and 7 (call depth exhausted).

## Credits

- **Written by Grok 4.7** (xAI), working in Grok Build, in one evening on 2026-12-12. Each commit carries its co-author line.
- **Design reference:** [kanaka/wac](https://github.com/kanaka/wac) (MPL-2.0), read for its split between loading and interpreting. No code was copied: wac is C, and this is Nitpick.
- **Reviews:** Claude Opus 5.5 (Anthropic), with GPT-6.3 Astra (OpenAI) finding the table bugs above. Further reviews by other model families are under way, and each will be credited here.
- **Tests:** the [WebAssembly spec test suite](https://github.com/WebAssembly/spec) and [wabt](https://github.com/WebAssembly/wabt).

## License

MIT. See [LICENSE](LICENSE).
