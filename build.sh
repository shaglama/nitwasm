#!/bin/sh
# Build nitwasm into ./wasm.
#
#   ./build.sh NITPICK_DIR
#
# NITPICK_DIR is a checkout of https://github.com/alternative-intelligence-cp/nitpick at commit
# df875329, the compiler every published result was measured with, built and installed as its
# INSTALL.md says. The sources include its lib/nio.npk by a relative path, so the build stages
# them beside the checkout in .build/; nothing outside this folder is written.
#
# Tools: npkc (or set NPKC), llc-20 and ld.lld-20 from LLVM 20, and the runtime object
# (NPKRT, default ~/.local/lib/nitpick/npkrt.o).
set -eu
[ $# -eq 1 ] || { echo "usage: $0 NITPICK_DIR" >&2; exit 2; }
NP=$(cd "$1" && pwd)
[ -f "$NP/lib/nio.npk" ] || { echo "build.sh: no lib/nio.npk in $NP" >&2; exit 2; }
NPKC=${NPKC:-npkc}
NPKRT=${NPKRT:-$HOME/.local/lib/nitpick/npkrt.o}
[ -f "$NPKRT" ] || { echo "build.sh: no runtime object at $NPKRT (set NPKRT)" >&2; exit 2; }
if command -v git >/dev/null 2>&1 && git -C "$NP" rev-parse HEAD >/dev/null 2>&1; then
  case $(git -C "$NP" rev-parse HEAD) in
    df875329*) ;;
    *) echo "build.sh: note: $NP is not at df875329; results may differ from the README's" >&2 ;;
  esac
fi
HERE=$(cd "$(dirname "$0")" && pwd)
B=$HERE/.build
rm -rf "$B"
mkdir -p "$B/src/nitwasm/wasm"
cp "$HERE"/*.npk "$B/src/nitwasm/wasm/"
ln -s "$NP" "$B/nitpick"                 # ../../../nitpick/lib/nio.npk, seen from the staged sources
( cd "$B/src/nitwasm/wasm" && "$NPKC" wasm.npk -o "$B/w.ll" )
llc-20 -O2 -filetype=obj -relocation-model=static "$B/w.ll" -o "$B/w.o"
ld.lld-20 -static -o "$HERE/wasm" "$B/w.o" "$NPKRT"
echo "built $HERE/wasm"
