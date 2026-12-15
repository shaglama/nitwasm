# Converted spec suites: pinned sources

`tools/mksuites.sh [OUT]` rebuilds every suite below into `OUT` (default
`suites/`), one folder per `.wast` file, the layout `run_core.py` reads.
It needs `git`, `python3`, wabt **1.0.36** `wast2json` (`WAST2JSON=`) and,
for GC only, wasm-tools **1.264.0** (`WASM_TOOLS=`). `MKSUITES_ANY_WABT=1`
skips both version checks.

| Suite | Source (pinned commit) | Files | Converter and flags | Run with | Expected |
|---|---|---:|---|---|---:|
| `wasm-core` | WebAssembly/spec tag `wg-1.0` (977f97014c962f7bd1291fcc6d28b41a924882bf), `test/core`, rewritten (below) | 73 | wabt 1.0.36 `wast2json`, default | `--wasm1` | 18,480 |
| `wasm-6412` | WebAssembly/spec tag `wg-2.0` (fffc6e12fa454e475455a7b58d3b5dc343980c10), `test/core` | 9 | wabt 1.0.36, default | `--post` | 6,412 |
| `wasm-mv` | spec `wg-2.0`, `test/core` | 14 | wabt 1.0.36, default | `--post` | 1,403 |
| `wasm-simd` | spec `wg-2.0`, `test/core/simd` (all 58) | 58 | wabt 1.0.36, default | `--post` | 25,514 |
| `wasm-wg2` | spec `wg-2.0`, `test/core` (the table, element, linking and import files) | 8 | wabt 1.0.36, default | `--post` | 2,731 |
| `wasm-eh` | WebAssembly/wabt tag `1.0.36` (3e826ecde1adfba5f88d10d361131405637e65a3), `third_party/testsuite_legacy` | 4 | wabt 1.0.36, `--enable-exceptions --enable-tail-call` | `--post` | 84 |
| `wasm-gc` | WebAssembly/spec main 582e573f93151b1de47e7b552211a87ce3aa56d9 (2026-12-01), `test/core/gc` | 17 | wasm-tools 1.264.0 `json-from-wast`, default | `--post` | 720 |

The `wasm-wg2` expected count is the passing total: its `imports` file
scores 16 pass and 109 fail, on the pinned conversion as on the copy it
replaces, for the reason the README's results table gives (the double
`spectest` table import). The other seven files pass in full.

Run each with `python3 run_core.py <mode> --root suites/<suite> <names…>`;
`wasm-core` needs no names.

## The wg-1.0 rewrite

wabt 1.0.36 refuses two pieces of 1.0-era syntax, so the script rewrites the
wg-1.0 files before converting, keeping every line number:

- `(assert_return_canonical_nan A)` becomes `(assert_return A (T.const nan:canonical))`,
  and the arithmetic form the same way (conversions, f32, f64, float_exprs,
  float_misc). `T` is the export name's `f32.`/`f64.` prefix, else the first
  argument's type.
- `(elem $t …)` becomes `(elem (table $t) …)` in `elem.wast`, since wabt now
  reads `$t` there as the segment's name.
- Files are read with universal newlines, so the lone CR inside a comment in
  `comments.wast` becomes a line break. This matches the archive, whose later
  `comments` line numbers are one higher than the raw file gives.

## Byte comparison with `wasm-suites.tgz`

Every `.wasm`, `.wat` and `.json` the script writes, for all six archived
suites, is byte-identical to the archive's, except the `source_filename`
string at the top of each `.json`, which holds the converting machine's path.
With that string swapped, the `.json` files are identical too.

## GC: the converter isn't wabt

wabt can't read GC text (1.0.36 through 1.0.42 all stop at `(ref i31)`), so the
GC suite is converted with bytecodealliance `wasm-tools json-from-wast`
(1.264.0, the release current when the archive was made). The source is
pinned by line numbers: 582e573f is the only commit in spec history where all
17 files line up with the archive, and `test/core/gc` is unchanged from there
to main at c92c47aa (2026-12-11).
