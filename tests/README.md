# Tests

## The reproducers: `repro.py`

`tests/repro/` holds one small module per confirmed review finding. They come from the December 2026 review by Claude (management and Duet), Meta's Muse, Gemini, Codex and SubQ Savant. Each file is named by its finding number (`NN-…`); files named `c-…` are controls the interpreter already gets right. A refusal is always judged by `--store`'s `try`: simple mode also prints "bad wasm" for an export it can't call.

    python3 -I tests/repro.py path/to/wasm [--heavy]

- It prints each row that doesn't match, then FIXED and OPEN finding lists.
- It exits 1 if a control stopped matching.
- `--heavy` adds 38 (a 5M-iteration loop) and 39 (a huge `table.grow`, run under a 3 GB address-space limit).

**Expected outcomes come from V8, never from the interpreter.** `tests/repro/expected.tsv` is written by:

    python3 -I tests/tools/mkexpect.py path/to/wat2wasm path/to/node

That script:
- assembles each `.wat` with wabt (`--no-check`, parse only) into a committed `.wasm`;
- asks V8 (`tools/v8expect.js`) whether each module is valid and what each parameterless export returns;
- adds the few overrides V8 can't judge (strict `--wasm1`, imports V8 isn't given).

Files named `NN-text-…` test the text parser: they are fed as text.

**Not covered here:**
- findings 1–4 (suite reproducibility, eager `memory.grow`, quadratic block nesting, the call-depth count), which are measured, not reproduced;
- 9 (the suite runner's NaN check, fixed in `run_core.py`);
- 40 (the GC heap; wabt 1.0.36 can't write its GC text).

## The spec suites: `run_core.py`

`nan:arithmetic` now requires the quiet bit (finding 9). With that check, the f32 and f64 core files fail 152 each, and the SIMD `f32x4_rounding` and `f64x2_rounding` files fail 8 each. All of them are finding 8.
