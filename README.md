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
- Wasm 3.0's `try_table`/`exnref` exceptions, memory64, multi-memory, typed function references, relaxed SIMD and threads.

Tail calls (`return_call`, `return_call_indirect`, `return_call_ref`) run under `--post`. Each takes a frame, like an ordinary call, so tail recursion is bounded by the same 200-call depth limit and ends as exhausted past it.

**The text reader's subset.** The text reader refuses some valid text forms; the binary reader accepts every one of them. Refused: imports; float literals and the float operator spellings, including the saturating-truncation operators (140 refusals in a 322-case grammar sweep); SIMD, exception and GC syntax; an `i64` constant above 2^63−1 written as an unsigned number, decimal or hex (`9223372036854775808`, `18446744073709551615` and `0xffffffffffffffff` are all refused; `9223372036854775807` and `-1` run); the string escapes `\"`, `\\`, `\r` and `\u{…}`; a module identifier after `(module`; a call to a function defined later in the file; a named type; `call_indirect` naming its table; a label on `end`; a folded `br_table`; a block that names a type index (under `--post`); control nesting deeper than 64; flat (unparenthesised) global fields, and a memory written with flat fields in some positions; `offset=` on an element segment; data split across several strings; a local of reference type (under `--post`); `data.drop` and `memory.init` in text (under `--post`); and an export naming its index instead of a name.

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
| table_init | 744 | 0 |
| elem | 64 | 0 |
| linking | 102 | 0 |
| imports | 16 | 109 |

Every row of this table was re-measured on 2026-12-14, on a build of the current source. The `imports` row is different: that file imports the `spectest` table twice, and `--store` refuses the second import (before it was refused, the second import silently shared the first table and gave a wrong answer). The run still exits 0, but it prints 110 lines for the harness's 109 checks, so the harness scores later commands against lines that no longer match them: 16 pass and 109 fail under its line order, all from the one refusal.

6,000 randomly corrupted modules gave no crash, hang or internal error: every run ended as ran, refused, trapped or exhausted.

`tests/repro/` holds a small module for each confirmed review finding, and `tests/repro.py` checks them against V8's answers.

`tools/mksuites.sh` rebuilds every suite above from pinned upstream sources (spec tags `wg-1.0` and `wg-2.0`, wabt 1.0.36's legacy exception tests, and a pinned spec commit for GC), converted with wabt 1.0.36 and, for GC, wasm-tools 1.264.0. `tools/SUITES.md` lists each pin. Its output matches the suites these results came from byte for byte, apart from the converting machine's path recorded in each `.json`. The script was written by Claude Duet (Team).

## Known issues

- **Call depth is a fixed count (200 calls), not tied to stack use.** A deeper recursion ends as "exhausted" (exit 7).
- **`memory.grow` commits the memory at once,** up to the memory budget (`--memory`, 1 GiB by default). A grow past the budget returns -1.
- **GC objects are never freed** while a module runs.
- The text parser reads only the subset described above.
- **Segment order under a trap follows the spec text, not V8.** Segments instantiated before a trap stay applied, and drops happen in the spec's order; V8 drops every segment when instantiation traps.
- **Costs that grow faster than the work:** loading modules under `--store` is quadratic in the number of loads (10,000 loads take about 0.9 s; 100,000 about 34 s). A `ref.cast` between types in one 100,000-type rec group takes over 25 s at a 1,000,000-step budget, and a `call_indirect` across instances whose modules declare 100,000-type groups takes over 60 s at 100,000 steps. Both finish; neither is charged in proportion to the rest.
- **A v128 local's 16 bytes are charged against the memory budget and not refunded** when the call returns.
- **A `--steps` budget below a module's constant (instantiation) work ends a `--store` run before it prints,** so the output of commands that already ran is lost. The same holds for a refused script argument: the whole script fails, and no line of its output is printed.

## Build

Building needs Nitpick's compiler and runtime (`npkc`, `npkrt.o`) and LLVM 20 (`llc-20`, `ld.lld-20`). The current sources expect a Nitpick checkout three directories up. A self-contained build script is on the list.

```sh
npkc wasm.npk -o wasm.ll
llc-20 -O2 -filetype=obj -relocation-model=static wasm.ll -o wasm.o
ld.lld-20 -static -o wasm wasm.o npkrt.o
./wasm [--wasm1|--post] [--steps N] [--memory BYTES] module.wasm export_name
```

`--steps` limits the instructions each call may run (default 1,000,000,000), and `--memory` limits the store's memory (default 1 GiB). `--` ends option parsing, so an operand that looks like an option can be passed after it; an unrecognised `--x` before `--` is read as a file name, not refused as an unknown option.

`./wasm --post --share host.wasm script` runs a host with up to two guests that share the host's table 0 (script lines: `share guest.wasm` links a guest, any other word calls the host's export of that name; results print as `--store` prints them (a funcref's number is internal and differs between the two modes), or `void`, `trap` or `exhaust`). `--share` only models a guest whose one table is the host's table 0, so it refuses at link time (`bad wasm`, exit 4) a host without exactly one table; a guest whose tables are anything but one import of the host's table (no import, a table of its own, a second import or a `spectest` table); a guest with its own globals, memory, tags or start function; a guest whose active or passive element segment has an item kept as an expression (anything but a lone `ref.func` or `ref.null` whose type matches the segment's by index; a declarative segment may keep them, since it is never read); a guest table import whose element type differs from the host table's; and, when the host exports its table, an import whose field name is not one of the names it exports the table under. A spec engine would link some of these; `--share` refuses them rather than run them on the host's state. A third `share` line is refused even if it would not be used. A guest's segments are applied when it is shared; sharing a second guest does not apply the first guest's segments again. A guest's passive element items are refused at link time, not evaluated at each use. Results print as each call runs, and a line printed before an error exit is kept.

Script arguments (`--script`, and `--store`'s invoke lines) are checked against the parameter's type before the call. An i32 or f32 argument takes a value in [-2^31, 2^32) and is stored as its low 32 bits; an i64 or f64 argument takes a value in [-2^63, 2^64), stored as written; `null` is accepted only for a nullable reference parameter; a host integer for a reference parameter is accepted only for `anyref` and `externref`, and only in [0, 2^61); each lane of a v128 argument takes 0–255. Anything else is refused (exit 4). Under `--store`, a `spectest` table import is a fresh table for each importing module, and a module that imports the spectest table twice is refused. Scripts accept CR, LF and CRLF line endings, and a lone CR separates commands; a CR inside a file path or a registered name ends the name there, so such a name cannot be addressed from a script.

The exit codes are 0 (ran), 2 (usage), 3 (the file can't be read), 4 (refused), 6 (trap), 7 (exhausted: the step budget, the memory budget or the call depth) and 9 (an internal error, which is always a bug). No other code comes from the interpreter's own logic. If the interpreter itself faults at runtime — an unchecked error inside the interpreter, not in the module — the process exits with a code from 90 to 104 naming the fault (94 is the host heap running out of memory). Each of those is a bug; the 6,000-module fuzz produced none.

## Credits

- **Written with Grok.** The code was generated by Grok 4.7 (SpaceX Super Intelligence, formerly xAI), working in Grok Build, in one evening on 2026-12-12. Each commit carries its co-author line. This is AI-generated code: read it and test it as such.
- **Design reference:** [kanaka/wac](https://github.com/kanaka/wac) (MPL-2.0), read for its split between loading and interpreting. No code was copied: wac is C, and this is Nitpick.
- **Reviews and fixes (December 2026):** Claude Opus 5.5 (Anthropic): Nitpick's management seat, and Claude Duet; Muse Wonder (Meta); Gemini (Google); GPT-6.3 Astra and Codex (OpenAI); and Savant (SubQ). Each fix commit names its author. A final review is under way, and its reviewers will be credited here.
- **Tests:** the [WebAssembly spec test suite](https://github.com/WebAssembly/spec) and [wabt](https://github.com/WebAssembly/wabt).

## License

MIT. See [LICENSE](LICENSE).
