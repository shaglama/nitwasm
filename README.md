# nitwasm

**A WebAssembly interpreter written in [Nitpick](https://github.com/alternative-intelligence-cp/nitpick), a young systems language built around safety checks.**

> **Status: under review, not finished.** The first review round and two rounds of fixes are merged. A final review by several model families is running now. Known bugs are listed in [Known issues](#known-issues). Don't rely on it for anything yet.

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

Official spec tests converted with wabt's `wast2json`, run on an independent build (compiler commit `df875329`, `-O2`), with strict NaN checks:

| Suite | Files | Passed | Failed |
|---|---:|---:|---:|
| Wasm 1.0 core | 73 | 18,480 | 0 |
| Multi-value and reference types (part) | 14 | 1,403 | 0 |
| Sign extension, saturating conversions, bulk memory (wg-2.0) | 9 | 6,412 | 0 |
| SIMD | 58 | 25,514 | 0 |
| Exceptions (legacy) | 4 | 84 | 0 |
| GC | 17 | 720 | 0 |

The wg-2.0 table, element, linking and import files (spec tag `wg-2.0`, `--post`):

| File | Passed | Failed |
|---|---:|---:|
| table_size, table_grow, table_fill, table_copy | 1,805 | 0 |
| table_init | 743 | 1 |
| elem | 59 | 5 |
| linking | 102 | 0 |
| imports | 125 | 0 |

The six failures are listed in [Known issues](#known-issues).

6,000 randomly corrupted modules gave no crash, hang or internal error: every run ended as ran, refused, trapped or exhausted.

`tests/repro/` holds a small module for each confirmed review finding, and `tests/repro.py` checks them against V8's answers.

`tools/mksuites.sh` rebuilds every suite above from pinned upstream sources (spec tags `wg-1.0` and `wg-2.0`, wabt 1.0.36's legacy exception tests, and a pinned spec commit for GC), converted with wabt 1.0.36 and, for GC, wasm-tools 1.264.0. `tools/SUITES.md` lists each pin. Its output matches the suites these results came from byte for byte, apart from the converting machine's path recorded in each `.json`. The script was written by Claude Duet (Team).

## Known issues

- **Call depth is a fixed count (200 calls), not tied to stack use.** A deeper recursion ends as "exhausted" (exit 7).
- **`memory.grow` commits the memory at once,** up to the memory budget (`--memory`, 1 GiB by default). A grow past the budget returns -1.
- **GC objects are never freed** while a module runs.
- **`table.init` from a segment dropped at instantiation doesn't trap** (spec `table_init` line 453, `elem` line 350).
- **The item expressions of expression-form element segments aren't type-checked** against the table's element type (spec `elem` lines 495, 511 and 519).
- **A `funcref` read from an imported global loses its owner** when an element segment stores it (spec `elem` line 692).
- The text parser reads only the subset described above.

## Build

Building needs Nitpick's compiler and runtime (`npkc`, `npkrt.o`) and LLVM 20 (`llc-20`, `ld.lld-20`). The current sources expect a Nitpick checkout three directories up. A self-contained build script is on the list.

```sh
npkc wasm.npk -o wasm.ll
llc-20 -O2 -filetype=obj -relocation-model=static wasm.ll -o wasm.o
ld.lld-20 -static -o wasm wasm.o npkrt.o
./wasm [--wasm1|--post] [--steps N] [--memory BYTES] module.wasm export_name
```

`--steps` limits the instructions each call may run (default 1,000,000,000), and `--memory` limits the store's memory (default 1 GiB).

`./wasm --post --share host.wasm script` runs a host with up to two guests that share the host's table 0 (script lines: `share guest.wasm` links a guest, any other word calls the host's export of that name; results print as `--store` prints them (a funcref's number is internal and differs between the two modes), or `void`, `trap` or `exhaust`). `--share` only models a guest whose one table is the host's table 0, so it refuses at link time (`bad wasm`, exit 4) a host without exactly one table; a guest whose tables are anything but one import of the host's table (no import, a table of its own, a second import or a `spectest` table); a guest with its own globals, memory, tags or start function; a guest whose active or passive element segment has an item kept as an expression (anything but a lone `ref.func` or `ref.null` whose type matches the segment's by index; a declarative segment may keep them, since it is never read); a guest table import whose element type differs from the host table's; and, when the host exports its table, an import whose field name is not one of the names it exports the table under. A spec engine would link some of these; `--share` refuses them rather than run them on the host's state.

The exit codes are 0 (ran), 2 (usage), 3 (the file can't be read), 4 (refused), 6 (trap), 7 (exhausted: the step budget, the memory budget or the call depth) and 9 (an internal error, which is always a bug).

## Credits

- **Written with Grok.** The code was generated by Grok 4.7 (SpaceX Super Intelligence, formerly xAI), working in Grok Build, in one evening on 2026-12-12. Each commit carries its co-author line. This is AI-generated code: read it and test it as such.
- **Design reference:** [kanaka/wac](https://github.com/kanaka/wac) (MPL-2.0), read for its split between loading and interpreting. No code was copied: wac is C, and this is Nitpick.
- **Reviews and fixes (December 2026):** Claude Opus 5.5 (Anthropic): Nitpick's management seat, and Claude Duet; Muse Wonder (Meta); Gemini (Google); GPT-6.3 Astra and Codex (OpenAI); and Savant (SubQ). Each fix commit names its author. A final review is under way, and its reviewers will be credited here.
- **Tests:** the [WebAssembly spec test suite](https://github.com/WebAssembly/spec) and [wabt](https://github.com/WebAssembly/wabt).

## License

MIT. See [LICENSE](LICENSE).
