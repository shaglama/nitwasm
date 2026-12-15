# nitwasm

**A WebAssembly interpreter written in [Nitpick](https://github.com/alternative-intelligence-cp/nitpick), a young systems language built around safety checks.**

> **Status: under review, not finished.** Grok wrote it in one evening. Reviewers from five model families then read it, and two rounds of fixes are merged. A final review on 2026-12-14 found 22 more faults, each confirmed against V8; all 22 are fixed. One more (A23) was found afterwards and is listed in [Known issues](#known-issues). Fixes land here as they are made. Don't rely on it for anything.

nitwasm decodes, validates and runs WebAssembly binary modules, and reads a subset of the text format. It's about 13,200 lines of Nitpick, with no C bridge and no `wild` (Nitpick's unchecked escape).

## What it runs

| Mode | Features |
|---|---|
| default (`--wasm1`) | WebAssembly 1.0 |
| `--post` | 1.0 plus sign-extension, saturating float-to-int, bulk memory and tables, multi-value, `funcref`/`externref`, SIMD (`v128`), the **legacy** exception proposal (`try`/`catch`/`delegate`/`rethrow`) and GC |

**Not yet:**
- Wasm 3.0's `try_table`/`exnref` exceptions, memory64, multi-memory, typed function references, relaxed SIMD and threads.

Tail calls `return_call` and `return_call_indirect` run under `--post`; `return_call_ref` is refused (exit 4). Each takes a frame, like an ordinary call, so tail recursion is bounded by the same 200-call depth limit and ends as exhausted past it.

**The text reader's subset.** Function exports, calls, `start` and element segments accept a function index or `$name`, including a function defined later. Both flat and folded `global.get` and `global.set` accept an index or `$name`. Blocks, loops and `if` accept inline signatures, including empty result groups. Parameters and multiple results require `--post`. The reader accepts `\"` and `\\` in strings.

The text reader still refuses some forms that work when assembled to binary. These include imports, float literals and float operator spellings including saturating truncations (140 refusals in a 322-case grammar sweep), SIMD, exceptions and GC syntax. It also refuses an unsigned `i64` constant above 2^63−1 in decimal or hex (`9223372036854775808`, `18446744073709551615` and `0xffffffffffffffff` are refused, while `9223372036854775807` and `-1` run), the string escapes `\r` and `\u{…}`, a module identifier after `(module`, named type uses, `call_indirect` naming its table, a label on `end`, a folded `br_table`, a block with an explicit type index, flat global fields, flat memory fields in some positions, `offset=` on an element segment, data split across several strings, `memory.copy` and `memory.fill`, the `table.*` and `ref.*` instructions, `elem.drop`, a data segment written `(data (offset …) …)`, a `(type $name)` use and, under `--post`, reference locals, `data.drop` and `memory.init`. The nesting limit of 64 counts folded control constructs and folded expressions together; flat nesting is not capped.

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

On 2026-12-15 the runner's text-error and non-null reference checks were tightened (A15, A16). Every suite was re-run, and every count above stayed the same.

6,000 randomly corrupted modules gave no crash, hang or internal error: every run ended as ran, refused, trapped or exhausted.

`tests/repro/` holds a small module for each confirmed review finding, and `tests/repro.py` checks them against V8's answers.

`tools/mksuites.sh` rebuilds every suite above from pinned upstream sources (spec tags `wg-1.0` and `wg-2.0`, wabt 1.0.36's legacy exception tests, and a pinned spec commit for GC), converted with wabt 1.0.36 and, for GC, wasm-tools 1.264.0. `tools/SUITES.md` lists each pin. Its output matches the suites these results came from byte for byte, apart from the converting machine's path recorded in each `.json`. The script was written by Claude Duet (Team).

## Known issues

- **Call depth is a fixed count (200 calls), not tied to stack use.** A deeper recursion ends as "exhausted" (exit 7).
- **`memory.grow` commits the memory at once,** up to the memory budget (`--memory`, 1 GiB by default). A grow past the budget returns -1.
- **GC objects are never freed** while a module runs.
- The text parser reads only the subset described above.
- Folded operands count toward the text nesting limit. A chain of 64 folded adds returned 65, while 65 adds gave exit 4 (the binary returned 66).
- Use lowercase pairs of hex digits for encoded export names. In `--store`, `#4A` called Q (81), `#4a` called J (74), and `#0g` acted like `#10`. Both `--store` and `--script` dropped the last digit of `#4af` (74).
- An unreadable module in a `--store` script (`load` or `try`) gives exit 4. An unreadable script itself gives exit 3.
- All five `--share` error cases preserved the preceding result (`i32 74`).
- A closed stdout pipe in a plain run gave exit 9 with no diagnostic.
- Plain `--post` runs can print a blank line and exit 0. This happened for all four results tested (two i32s, v128, non-null externref and i31ref). Use `--script` to see the values.
- A `--store` line with just `call PATH` calls the empty export name. It returned 42, as did the explicit `call PATH #-`.
- `tests/repro.py` compares values as floats and treats 9007199254740992 and 9007199254740993 as equal.
- The wg-1.0 rewrite in `tools/mksuites.sh` changed one lone CR to LF in a comment and rewrote one `(elem $t …)` outside `elem.wast` in a two-file check.
- **Segment order under a trap follows the spec text, not V8.** Segments instantiated before a trap stay applied, and drops happen in the spec's order; V8 drops every segment when instantiation traps.
- **Costs that grow faster than the work:** loading modules under `--store` is quadratic in the number of loads (10,000 loads take about 0.9 s; 100,000 about 34 s). A `ref.cast` between types in one 100,000-type rec group takes over 25 s at a 1,000,000-step budget, and a `call_indirect` across instances whose modules declare 100,000-type groups takes over 60 s at 100,000 steps. Both finish; neither is charged in proportion to the rest.
- **A `try` still scans its whole body each time it is entered,** but since A8's fix (2026-12-15) the scan is charged to `--steps`: a loop that enters a `try` 10,000 times past 100,000 dead `nop`s is exhausted at once at a 100,000-step budget (before the fix it ran 44 s, uncharged), and after about 22 s at the default budget.
- **A `--steps` budget below a module's constant (instantiation) work ends a `--store` run before it prints,** so the output of commands that already ran is lost. The same holds for a refused script argument: the whole script fails, and no line of its output is printed.

### Found in the final review (2026-12-14), confirmed; A1–A8 fixed 2026-12-15

Five fresh reads of the whole tree (a last look by Claude Fable 5.2; the validator, SIMD and floats, the text reader and tools, and decoding and exceptions by Claude Opus 5.5). Each item below was reproduced on a build of the current source and compared with V8 (Node 24.24.0). All eight are fixed (2026-12-15); each fix was checked against the reproducer that found it.

**Execution and validation**
- **A1.** **Fixed 2026-12-15.** A tag imported after a function import was treated as a new tag under `--store`; H2 now prints `i32 1`.
- **A2.** **Fixed 2026-12-15.** Under `--store`, segment drops weren't seen by `array.new_data` and the other GC segment instructions; H3 under `--store` now traps.
- **A3.** **Fixed 2026-12-15.** An unset non-nullable local could be read; the module is now refused.
- **A4.** **Fixed 2026-12-15.** `array.new_data` and `array.init_data` never checked the data segment index, nor required the DataCount section that a data index in code needs; both are now refused, as V8 refuses them.
- **A5.** **Fixed 2026-12-15.** `array.new_fixed` in dead code could loop up to 2³² times during validation, uncharged; a count past 10,000 is now refused at once.
- **A6.** **Fixed 2026-12-15.** Every v128 result permanently took 16 bytes of the memory budget, so a long SIMD loop ended as exhausted at 1 MiB; the S1 loop now prints 100000 at 1 MiB.
- **A7.** **Fixed 2026-12-15.** Function types are capped at 1,000 parameters and 1,000 results at decode; the measured reproducer (a 65,536-result type called 50,000 times, 17 s and a runtime fault on the old build) is refused at once.
- **A8.** **Fixed 2026-12-15.** Branch-target rescans are charged to `--steps` and `catch` bookkeeping is dropped when its frame pops; the scan reproducer now exhausts inside a 200,000-step budget instead of completing, and a 3,000,000-iteration throw/catch loop's peak memory fell from 32 MiB to 8 MiB.

**Found later, by Savant through driftread (2026-12-15), confirmed against V8, not yet fixed**
- **A23.** A table's initialiser may read a defined global. `(global funcref (ref.null func)) (table 1 funcref (global.get 0))` runs; V8 refuses it ("Invalid global index"), since only imported globals may be read there.

**Measured and fixed 2026-12-15:** the quadratic export-name check (40,000 exports took 7.2 s, now 0.04 s), malformed block types accepted under `--post`, some branch checks skipped in dead code, a typed `select` refused, deep subtype chains (now refused at decode past 64 links) and uncharged f64 conversions (an `f64x2.mul` loop ran 206 s, now 15 s; an `f64.mul` loop 81 s, now 3 s). A dead `validate` function was deleted. The quadratic text work was fixed in the F-text round (the digit-string rebuild) and by popping the label stack in place. Part of the SIMD read (a dead first loop in the `load*_lane` helpers, duplicated float helpers) is cleanup, not a fault, and is left as it is.

## Build

Building needs [Nitpick](https://github.com/alternative-intelligence-cp/nitpick) at commit `df875329`, the compiler every result above was measured with, built and installed as its INSTALL.md says, and LLVM 20 (`llc-20`, `ld.lld-20`).

```sh
git clone https://github.com/alternative-intelligence-cp/nitpick && git -C nitpick checkout df875329
# build and install it as nitpick/INSTALL.md says, then:
./build.sh path/to/nitpick          # NPKC and NPKRT override the compiler and runtime object
./wasm [--wasm1|--post] [--steps N] [--memory BYTES] module.wasm export_name
```

`build.sh` stages the sources in `.build/` beside a link to the checkout (they include its `lib/nio.npk` by a relative path) and writes nothing outside this folder. With the compiler and runtime the results were measured with, it rebuilds the tested binary byte for byte (sha256 `3d8fd55f83c0a8e2…`).

`--steps` limits the instructions each call may run (default 1,000,000,000), and `--memory` limits the store's memory (default 1 GiB). `--` ends option parsing, so an operand that looks like an option can be passed after it; an unrecognised `--x` before `--` is read as a file name, not refused as an unknown option.

`./wasm --post --share host.wasm script` runs a host with up to two guests that share the host's table 0 (script lines: `share guest.wasm` links a guest, any other word calls the host's export of that name; results print as `--store` prints them (a funcref's number is internal and differs between the two modes), or `void`, `trap` or `exhaust`). `--share` only models a guest whose one table is the host's table 0, so it refuses at link time (`bad wasm`, exit 4) a host without exactly one table; a guest whose tables are anything but one import of the host's table (no import, a table of its own, a second import or a `spectest` table); a guest with its own globals, memory, tags or start function; a guest whose active or passive element segment has an item kept as an expression (anything but a lone `ref.func` or `ref.null` whose type matches the segment's by index; a declarative segment may keep them, since it is never read); a guest table import whose element type differs from the host table's; and, when the host exports its table, an import whose field name is not one of the names it exports the table under. A spec engine would link some of these; `--share` refuses them rather than run them on the host's state. A third `share` line is refused even if it would not be used. A guest's segments are applied when it is shared; sharing a second guest does not apply the first guest's segments again. A guest's passive element items are refused at link time, not evaluated at each use. Results print as each call runs, and a line printed before an error exit is kept.

Script arguments (`--script`, and `--store`'s invoke lines) are written one per parameter as a type word followed by the value (for example `run i32 3`); the type word is read and skipped, never checked against the parameter's type. The values themselves are checked before the call. An i32 or f32 argument takes a value in [-2^31, 2^32) and is stored as its low 32 bits; an i64 or f64 argument takes a value in [-2^63, 2^64), stored as written; `null` is accepted only for a nullable reference parameter; a host integer for a reference parameter is accepted only for `anyref` and `externref`, and only in [0, 2^61); each lane of a v128 argument takes 0–255. Anything else is refused (exit 4). Under `--store`, a `spectest` table import is a fresh table for each importing module, and a module that imports the spectest table twice is refused. A `get:` line naming a v128 global prints nothing. Scripts accept CR, LF and CRLF line endings, and a lone CR separates commands; a CR inside a file path or a registered name ends the name there, so such a name cannot be addressed from a script.

The exit codes are 0 (ran), 2 (usage), 3 (the file can't be read, except for modules inside a `--store` script), 4 (refused), 6 (trap), 7 (exhausted: the step budget, the memory budget or the call depth) and 9 (an internal error or a failed output write). Two details the list hides: under `--store`, a `load` or `try` line naming a file that cannot be read is refused (exit 4), not a read error (exit 3); and in the script modes a call that traps or is exhausted prints `trap` or `exhaust` and the run still exits 0. No other code comes from the interpreter's own logic. If the interpreter itself faults at runtime — an unchecked error inside the interpreter, not in the module — the process exits with a code from 90 to 104 naming the fault (94 is the host heap running out of memory). Each of those is a bug; the 6,000-module fuzz produced none.

## Credits

- **Written with Grok.** The code was generated by Grok 4.7 (SpaceX Super Intelligence, formerly xAI), working in Grok Build, in one evening on 2026-12-12. Each commit carries its co-author line. This is AI-generated code: read it and test it as such.
- **Design reference:** [kanaka/wac](https://github.com/kanaka/wac) (MPL-2.0), read for its split between loading and interpreting. No code was copied: wac is C, and this is Nitpick.
- **A team of models reviewed and fixed it (December 2026).** Each fix commit names its author.
  - **First review (five model families):** Claude Opus 5.5 and Claude Duet (Anthropic), Muse Wonder (Meta), Gemini (Google), GPT-6.3 Astra and Codex (OpenAI), and Savant (SubQ), which read the whole tree against the WebAssembly specification in one request.
  - **Fixes:**
    - Muse Wonder (Meta): GC casts and references, resource limits, the script reader, the documents, part of the first round, and the 2026-12-15 round that fixed A1–A8 with the measured last-look items ([its notes](docs/fix-rounds/2026-12-15-A1-A8.md)).
    - Claude Duet, on both Claude accounts (Anthropic): segments and drops, tables and linking, `--share`, part of the first round, and the suite rebuild script.
    - Codex, GPT-6.3 Astra (OpenAI): the text parser and the command line.
    - Gemini 4 Neon (Google): validation and decoding, and part of the first round.
    - Claude Sonnet 5.5 (Anthropic, through agy) and Claude Opus 5.5 reviewed fix packages before they landed.
    - Claude Opus 5.5, Nitpick's management seat, ran the gate on every fix, landed each one, and fixed some itself.
  - **Final review (2026-12-14):** Claude Fable 5.2 and Claude Opus 5.5 (Anthropic); every finding was reproduced against V8 before it was listed.
  - **After publishing (2026-12-15):** Savant (SubQ), reading the code against the WebAssembly spec in one request with driftread, found A23, which the final review had missed.
  - **Before publishing (2026-12-15):** Claude Opus 5.5 compared the code with wac (no translated code found), checked SpaceX Super Intelligence's terms for Grok Build output, and scrubbed the tree.
- **Tests:** the [WebAssembly spec test suite](https://github.com/WebAssembly/spec) and [wabt](https://github.com/WebAssembly/wabt).

## License

MIT. See [LICENSE](LICENSE).
