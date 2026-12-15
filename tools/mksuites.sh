#!/usr/bin/env bash
# Rebuild nitwasm's converted spec-test suites from pinned upstream sources.
#
#   tools/mksuites.sh [OUT]          OUT defaults to ./suites
#
# Environment:
#   WAST2JSON   wabt's wast2json (default: on PATH). Pinned to wabt 1.0.36;
#               another version is refused unless MKSUITES_ANY_WABT=1.
#   SRC_CACHE   where upstream checkouts go (default: $OUT/.src)
#   WASM_TOOLS  bytecodealliance wasm-tools 1.264.0, for the GC suite only.
#               wabt can't read GC text, so without it the GC suite is skipped.
#
# Each suite is laid out the way run_core.py reads it:
#   OUT/<suite>/<name>/<name>.json  plus that file's .wasm/.wat modules.
# Pins and expected counts are listed in tools/SUITES.md.
set -euo pipefail

OUT=${1:-suites}
WAST2JSON=${WAST2JSON:-wast2json}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
SRC_CACHE=${SRC_CACHE:-$OUT/.src}
mkdir -p "$SRC_CACHE"

# ---- pins (keep in step with tools/SUITES.md) ----
SPEC_URL=https://github.com/WebAssembly/spec
SPEC_WG1=977f97014c962f7bd1291fcc6d28b41a924882bf   # tag wg-1.0
SPEC_WG2=fffc6e12fa454e475455a7b58d3b5dc343980c10   # tag wg-2.0
WABT_URL=https://github.com/WebAssembly/wabt
WABT_136=3e826ecde1adfba5f88d10d361131405637e65a3   # tag 1.0.36 (legacy EH tests)
SPEC_GC=582e573f93151b1de47e7b552211a87ce3aa56d9    # spec main, 2026-12-01 (test/core/gc)

ver=$("$WAST2JSON" --version 2>/dev/null || true)
if [ "$ver" != "1.0.36" ] && [ "${MKSUITES_ANY_WABT:-0}" != 1 ]; then
  echo "mksuites: wast2json reports '$ver'; the pins need wabt 1.0.36" >&2
  echo "          (set MKSUITES_ANY_WABT=1 to go on anyway)" >&2
  exit 1
fi

# checkout URL COMMIT -> prints the checkout's path
checkout() {
  local url=$1 commit=$2 dir="$SRC_CACHE/$2"
  if [ ! -e "$dir/.done" ]; then
    rm -rf "$dir"
    git init -q "$dir"
    git -C "$dir" fetch -q --depth 1 "$url" "$commit"
    git -C "$dir" -c advice.detachedHead=false checkout -q FETCH_HEAD
    [ "$(git -C "$dir" rev-parse HEAD)" = "$commit" ] || { echo "mksuites: $url gave the wrong commit" >&2; exit 1; }
    touch "$dir/.done"
  fi
  echo "$dir"
}

# convert SUITE SRCDIR "FLAGS" NAME...
convert() {
  local suite=$1 src=$2 flags=$3; shift 3
  local n
  rm -rf "${OUT:?}/$suite"
  for n in "$@"; do
    mkdir -p "$OUT/$suite/$n"
    # shellcheck disable=SC2086
    (cd "$OUT/$suite/$n" && "$WAST2JSON" $flags "$src/$n.wast" -o "$n.json")
  done
  echo "mksuites: $suite: $# files"
}

wg1=$(checkout "$SPEC_URL" "$SPEC_WG1")
wg2=$(checkout "$SPEC_URL" "$SPEC_WG2")
wabt=$(checkout "$WABT_URL" "$WABT_136")

# Wasm 1.0 core: the 73 files run_core.py runs by default (--wasm1).
# wabt 1.0.36 no longer reads two pieces of wg-1.0 syntax, so the files are
# rewritten first, keeping every line number:
#   (assert_return_canonical_nan A) -> (assert_return A (T.const nan:canonical))
#   (assert_return_arithmetic_nan A) -> the same with nan:arithmetic
#     T is the f32/f64 prefix of the export's name, else the first argument's type;
#   (elem $t ...) -> (elem (table $t) ...)   (elem.wast: $t is the table);
# and every file is read with universal newlines, so the lone CR inside a comment
# in comments.wast becomes a line break (this shifts its later lines by one).
wg1fix="$SRC_CACHE/wg-1.0-fixed"
rm -rf "$wg1fix"; mkdir -p "$wg1fix"
python3 -I - "$wg1/test/core" "$wg1fix" <<'PY'
import re, sys
from pathlib import Path
NAN = re.compile(r'\(assert_return_(canonical|arithmetic)_nan (\(invoke "([^"]*)"((?: \((?:f32|f64|i32|i64)\.const [^()]*\))*)\))\)')
def nan(m):
    kind, action, name, args = m.groups()
    t = name[:3] if name[:4] in ("f32.", "f64.") else re.search(r'\((f32|f64)\.const', args).group(1)
    return f'(assert_return {action} ({t}.const nan:{kind}))'
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
for f in sorted(src.glob('*.wast')):
    text = f.read_text(encoding='utf-8')
    text = NAN.sub(nan, text)
    text = text.replace('(elem $t ', '(elem (table $t) ')
    (dst / f.name).write_text(text, encoding='utf-8')
PY
convert wasm-core "$wg1fix" "" \
  i32 i64 conversions local_get local_set local_tee call block loop if br br_if \
  return memory data globals call_indirect elem start float_literals f32 f64 \
  address align binary-leb128 binary break-drop br_table comments const custom \
  endianness exports f32_bitwise f32_cmp f64_bitwise f64_cmp fac float_exprs \
  float_memory float_misc forward func_ptrs func imports inline-module int_exprs \
  int_literals labels left-to-right linking load memory_grow memory_redundancy \
  memory_size memory_trap names nop select skip-stack-guard-page stack store \
  switch token traps type unreachable unreached-invalid unwind \
  utf8-custom-section-id utf8-import-field utf8-import-module utf8-invalid-encoding

# Past-1.0 set: sign extension, saturating conversions, bulk memory (--post).
convert wasm-6412 "$wg2/test/core" "" \
  i32 i64 conversions binary-leb128 memory_copy memory_fill memory_init bulk data

# Multi-value and reference-type slice (--post).
convert wasm-mv "$wg2/test/core" "" \
  ref_null ref_is_null ref_func table_get table_set func block call if br loop \
  call_indirect select return

# wg-2.0 table and linking set (--post): the table instructions and the
# cross-module files whose wg-1.0 versions in wasm-core predate them.
# (The copy of these used before this block existed was converted by
# hand; its imports file did not match the pinned source.)
convert wasm-wg2 "$wg2/test/core" "" \
  table_size table_grow table_fill table_copy table_init elem linking imports

# SIMD: every file in test/core/simd (--post).
simd=$(cd "$wg2/test/core/simd" && ls ./*.wast | sed 's#^\./##; s#\.wast$##')
# shellcheck disable=SC2086
convert wasm-simd "$wg2/test/core/simd" "" $simd

# Legacy exception handling (--post).
convert wasm-eh "$wabt/third_party/testsuite_legacy" "--enable-exceptions --enable-tail-call" \
  throw rethrow try_catch try_delegate

# GC (--post). wabt can't read GC text, so this suite uses
# wasm-tools 1.264.0 json-from-wast, default flags.
if [ -n "${WASM_TOOLS:-}" ]; then
  wtver=$("$WASM_TOOLS" --version 2>/dev/null | awk '{print $2}')
  if [ "$wtver" != "1.264.0" ] && [ "${MKSUITES_ANY_WABT:-0}" != 1 ]; then
    echo "mksuites: wasm-tools reports '$wtver'; the GC pin needs 1.264.0" >&2
    exit 1
  fi
  gc=$(checkout "$SPEC_URL" "$SPEC_GC")
  rm -rf "${OUT:?}/wasm-gc"
  for n in array array_copy array_fill array_init_data array_init_elem array_new_data \
           array_new_elem binary-gc br_on_cast br_on_cast_fail extern i31 ref_cast \
           ref_eq ref_test struct type-subtyping; do
    mkdir -p "$OUT/wasm-gc/$n"
    (cd "$OUT/wasm-gc/$n" && "$WASM_TOOLS" json-from-wast "$gc/test/core/gc/$n.wast" \
        -o "$n.json" --wasm-dir .)
  done
  echo "mksuites: wasm-gc: 17 files"
else
  echo "mksuites: wasm-gc skipped (set WASM_TOOLS; see tools/SUITES.md)"
fi

echo "mksuites: done; suites are in $OUT"
