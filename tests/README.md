# Tests

## The reproducers: `repro.py`

`tests/repro/` holds one small module per confirmed review finding. They come from the December 2026 review by Claude (management and Duet), Meta's Muse, Gemini, Codex and SubQ Savant. Each file is named by its finding number (`NN-…`); files named `c-…` are controls the interpreter already gets right. A refusal is always judged by `--store`'s `try`: simple mode also prints "bad wasm" for an export it can't call.

    python3 -I tests/repro.py path/to/wasm [--heavy]

- It prints each row that doesn't match, then FIXED and OPEN finding lists.
- It exits 1 if a control stopped matching.
- `--heavy` adds 38 (a 5M-iteration loop) and 39 (a huge `table.grow`, run under a 3 GB address-space limit).

**Expected outcomes come from V8, never from the interpreter.** Two rows are weaker than that, and are known to be: finding 22's expectation is "ran" and finding 26's is "load-ok", where the project's own `v8expect.js` returns a real answer for each (a function; 17 zeros). The text fixtures' (`NN-text-…`) expectations are generated from WABT, not V8, so the gate cannot catch a text/binary divergence for them. `tests/repro/expected.tsv` is written by:

    python3 -I tests/tools/mkexpect.py path/to/wat2wasm path/to/node

That script:
- assembles each `.wat` with wabt (`--no-check`, parse only) into a committed `.wasm`;
- asks V8 (`tools/v8expect.js`) whether each module is valid and what each parameterless export returns;
- adds the few overrides V8 can't judge (strict `--wasm1`, imports V8 isn't given).
- Regenerating does not reproduce the committed file exactly: it yields 133 data rows against the committed 134. The missing row is `04-depth-gc`, whose syntax wabt cannot assemble; the generator prints a SKIP line for it, naming the reason, though a committed binary for it exists and runs.

Files named `NN-text-…` test the text parser: they are fed as text.

The comparator in `repro.py` converts both sides to Python floats, so two integers that differ by less than float precision (9007199254740993 against an expected 9007199254740992) compare equal. Rows near that range are weaker than they look.

Rows that measure time can flip between runs on the same binary (a `--steps` timing row has been seen both timing out and passing); a single flipped timing row is not, by itself, a regression.

`tests/text-shapes/` holds small text inputs for lexer shapes a review flagged: a UTF-8 comment and an emoji comment at end of file with no newline, names written `$$`, `$a$` and `$1`, a comment ending in a lone CR followed by code, and a flat `if`/`else`/`end` inside a `(then …)`. One more, `string-blockcomment.wat`, has a string immediately followed by a block comment with no space between them. All six are accepted.

**Not covered here:**
- findings 1, 2 and 9, for which no reproducer module exists (1 and 2 are measured, not reproduced; 9 was the suite runner's NaN check, fixed in `run_core.py` and exercised by the suites);
- 40 (a source module exists but there is no gate row for it; wabt 1.0.36 can't write its GC text).
- Findings 3 and 4 do have modules and gate rows, and run FIXED.

## The spec suites: `run_core.py`

`nan:arithmetic` now requires the quiet bit (finding 9). An earlier version of this file recorded the f32 and f64 core files failing 152 each and the SIMD rounding files failing 8 each under that check, all of it finding 8. That is no longer true: measured on the current build, `f32` and `f64` pass 2511 of 2511 and `simd_f32x4_rounding` and `simd_f64x2_rounding` pass 200 of 200, with no failures.
