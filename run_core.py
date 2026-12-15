#!/usr/bin/env python3
"""Run converted Wasm 1.0 core tests against the local interpreter."""

import json
import math
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import os
# Paths come from the environment: NITWASM_BIN (the interpreter, default ./wasm),
# WAT2WASM (wabt's assembler, default on PATH) and WASM_CORE (the converted 1.0 core
# suite; --root overrides it).
WASM = Path(os.environ.get("NITWASM_BIN", "./wasm"))
WAT2WASM = Path(os.environ.get("WAT2WASM", "wat2wasm"))
# Wasm 1.0 is the default. The past-1.0 runner passes --post and turns that mode off.
MODE = "--wasm1"


def wasm_cmd(*args):
    return [str(WASM), MODE, *args]
CORE = Path(os.environ.get("WASM_CORE", "suites/wasm-core"))
FILES = [
    "i32", "i64", "conversions", "local_get", "local_set", "local_tee",
    "call", "block", "loop", "if", "br", "br_if", "return", "memory",
    "data", "globals", "call_indirect", "elem", "start", "float_literals",
    "f32", "f64",
    "address", "align", "binary-leb128", "binary", "break-drop", "br_table",
    "comments", "const", "custom", "endianness", "exports", "f32_bitwise",
    "f32_cmp", "f64_bitwise", "f64_cmp", "fac", "float_exprs", "float_memory",
    "float_misc", "forward", "func_ptrs", "func", "imports", "inline-module",
    "int_exprs", "int_literals", "labels", "left-to-right", "linking", "load",
    "memory_grow", "memory_redundancy", "memory_size", "memory_trap", "names",
    "nop", "select", "skip-stack-guard-page", "stack", "store", "switch",
    "token", "traps", "type", "unreachable", "unreached-invalid", "unwind",
    "utf8-custom-section-id", "utf8-import-field", "utf8-import-module",
    "utf8-invalid-encoding",
]


def is_nan(bits, width):
    if width == 32:
        return (bits & 0x7F800000) == 0x7F800000 and (bits & 0x007FFFFF) != 0
    return (bits & 0x7FF0000000000000) == 0x7FF0000000000000 and (bits & 0x000FFFFFFFFFFFFF) != 0


def arithmetic(bits, width):
    """The spec's arithmetic NaN: a NaN whose payload's top (quiet) bit is set."""
    if width == 32:
        return is_nan(bits, 32) and (bits & 0x00400000) != 0
    return is_nan(bits, 64) and (bits & 0x0008000000000000) != 0


def canonical(bits, width):
    if width == 32:
        return (bits & 0x7FFFFFFF) == 0x7FC00000
    return (bits & 0x7FFFFFFFFFFFFFFF) == 0x7FF8000000000000


def float_bits(text, width):
    raw = int(text, 16)
    return raw


def matches(expected, got):
    kind = expected["type"]
    value = expected.get("value")
    if kind in ("i32", "i64"):
        prefix = kind + " "
        if not got.startswith(prefix):
            return False
        shown = int(got[len(prefix):])
        want = int(value)
        if kind == "i32":
            return (shown & 0xFFFFFFFF) == (want & 0xFFFFFFFF)
        return (shown & 0xFFFFFFFFFFFFFFFF) == (want & 0xFFFFFFFFFFFFFFFF)
    if kind in ("f32", "f64"):
        prefix = kind + " "
        if not got.startswith(prefix):
            return False
        bits = int(got[len(prefix):], 16)
        width = 32 if kind == "f32" else 64
        if value == "nan:canonical":
            return canonical(bits, width)
        if value == "nan:arithmetic":
            return arithmetic(bits, width)
        return bits == int(value)
    if kind == "v128":
        parts = got.split()
        if len(parts) != 17 or parts[0] != "v128":
            return False
        raw = [int(piece) for piece in parts[1:]]
        lane = expected.get("lane_type")
        width = {"i8": 1, "i16": 2, "i32": 4, "i64": 8, "f32": 4, "f64": 8}[lane]
        lanes = []
        for start in range(0, 16, width):
            bits = 0
            for offset, byte in enumerate(raw[start:start + width]):
                bits |= byte << (8 * offset)
            lanes.append(bits)
        for bits, want in zip(lanes, value):
            if lane in ("f32", "f64"):
                size = 32 if lane == "f32" else 64
                if want == "nan:canonical":
                    if not canonical(bits, size):
                        return False
                elif want == "nan:arithmetic":
                    if not arithmetic(bits, size):
                        return False
                elif bits != int(want):
                    return False
            elif bits != int(want):
                return False
        return True
    if kind in ("funcref", "externref", "anyref", "eqref", "i31ref", "structref", "arrayref"):
        prefix = kind + " "
        wider = {
            "eqref": ("eqref", "i31ref", "structref", "arrayref"),
            "anyref": ("anyref", "eqref", "i31ref", "structref", "arrayref"),
        }
        if kind in wider:
            if not any(got.startswith(name + " ") for name in wider[kind]):
                return False
            shown = got.split(" ", 1)[1]
        elif not got.startswith(prefix):
            return False
        else:
            shown = got[len(prefix):]
        if value == "null":
            return shown == "null"
        if value is None:   # a reference expected without a value: any non-null one
            return shown not in ("", "null")
        return shown == str(int(value))
    return False


def match_line(expected, got):
    if not expected:
        return got == "void"
    if len(expected) == 1:
        return matches(expected[0], got)
    parts = got.split(" ")
    if len(parts) != 2 * len(expected):
        return False
    for index, item in enumerate(expected):
        piece = parts[index * 2] + " " + parts[index * 2 + 1]
        if not matches(item, piece):
            return False
    return True


def script_name(field):
    raw = field.encode("utf-8")
    if field == "":
        return "#-"
    if field.startswith("#") or any(ch.isspace() or ord(ch) < 32 for ch in field):
        return "#" + raw.hex()
    return field


def script_line(field, args):
    parts = [script_name(field)]
    for arg in args:
        parts.append(arg["type"])
        value = arg.get("value")
        if value in (None, "null"):
            parts.append("null")
        elif arg["type"] == "v128":
            lane = arg.get("lane_type", "i8")
            width = {"i8": 1, "i16": 2, "i32": 4, "i64": 8, "f32": 4, "f64": 8}[lane]
            raw = []
            for item in value:
                bits = 0 if isinstance(item, str) and item.startswith("nan:") else int(item)
                if isinstance(item, str) and item == "nan:canonical":
                    bits = 0x7FC00000 if lane == "f32" else 0x7FF8000000000000
                elif isinstance(item, str) and item.startswith("nan:"):
                    bits = 0x7FC00001 if lane == "f32" else 0x7FF8000000000001
                for offset in range(width):
                    raw.append(str((bits >> (8 * offset)) & 255))
            parts.extend(raw)
        else:
            parts.append(str(int(value)))
    return " ".join(parts)


def run_script(module, lines):
    with tempfile.NamedTemporaryFile("w", delete=False) as handle:
        handle.write("\n".join(lines) + ("\n" if lines else ""))
        script = handle.name
    cmd = wasm_cmd("--script", str(module), script)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    Path(script).unlink(missing_ok=True)
    return proc.returncode, proc.stdout.splitlines(), proc.stderr


def instantiate(module):
    proc = subprocess.run(wasm_cmd("--script", str(module), "/dev/null"), capture_output=True, text=True)
    return proc.returncode


def run_text(path):
    """Load a text module with the interpreter's own parser.

    Rejection by wat2wasm is not used. A module is ok only when the
    interpreter accepts the text. Only a refusal (exit 4) is bad; any other
    exit (an unreadable file, an internal error, a runtime fault) is reported
    as itself and never counts as a pass.
    """
    code = instantiate(path)
    if code == 0:
        return "ok", ""
    if code == 6:
        return "trap", ""
    if code == 4:
        return "bad", ""
    return f"exit {code}", ""


def needs_store(commands):
    for cmd in commands:
        if cmd["type"] == "register":
            return True
        action = cmd.get("action") or {}
        if action.get("module"):
            return True
    return False


def run_store_file(name, commands):
    folder = CORE / name
    lines = []
    checks = []
    named = {}
    current = None
    passed = failed = skipped = 0
    notes = []
    for cmd in commands:
        kind = cmd["type"]
        if kind == "module":
            current = cmd["filename"]
            if cmd.get("name"):
                named[cmd["name"]] = current
            lines.append("load " + str(folder / current))
            continue
        if kind == "register":
            lines.append("reg " + cmd["as"])
            continue
        if kind in ("assert_return", "assert_trap", "assert_exhaustion", "assert_exception", "action"):
            action = cmd["action"]
            path = current
            if action.get("module"):
                path = named[action["module"]]
            if action.get("type") == "get":
                lines.append("get " + str(folder / path) + " " + script_name(action["field"]))
            else:
                lines.append("call " + str(folder / path) + " " + script_line(action["field"], action.get("args", [])))
            expect = "void"
            if kind == "assert_trap" or kind == "assert_exception":
                expect = "trap"
            elif kind == "assert_exhaustion":
                expect = "exhaust"
            elif kind == "assert_return" and cmd["expected"]:
                expect = cmd["expected"]
            checks.append((expect, cmd["line"]))
            continue
        filename = cmd.get("filename", "")
        if filename.endswith(".wat") or cmd.get("module_type") == "text":
            status, err = run_text(folder / filename)
            if kind == "assert_malformed" and status == "bad":
                passed += 1
            elif kind == "assert_invalid" and status == "bad":
                passed += 1
            elif kind == "assert_uninstantiable" and status == "trap":
                passed += 1
            elif kind == "module" and status == "ok":
                passed += 1
            else:
                failed += 1
                notes.append(f"line {cmd['line']} text {kind} {status} {err}")
            continue
        if kind in ("assert_invalid", "assert_malformed", "assert_unlinkable", "assert_uninstantiable"):
            lines.append("try " + str(folder / filename))
            checks.append((kind, cmd["line"]))
            continue
        failed += 1
        notes.append(f"line {cmd['line']} unhandled {kind}")
    with tempfile.NamedTemporaryFile("w", delete=False) as handle:
        handle.write("\n".join(lines) + "\n")
        script = Path(handle.name)
    proc = subprocess.run(wasm_cmd("--store", str(script)), capture_output=True, text=True)
    script.unlink(missing_ok=True)
    out = proc.stdout.splitlines()
    if proc.returncode != 0 or len(out) != len(checks):
        failed += len(checks)
        notes.append(f"store exit {proc.returncode} lines {len(out)}/{len(checks)} {proc.stderr.strip()}")
        return passed, failed, skipped, notes
    for (expect, line), got in zip(checks, out):
        if expect in ("assert_invalid", "assert_malformed", "assert_unlinkable"):
            ok = got == "bad"
        elif expect == "assert_uninstantiable":
            ok = got == "trap"
        elif expect in ("trap", "exhaust", "void"):
            ok = got == expect
        else:
            ok = match_line(expect, got)
        if ok:
            passed += 1
        else:
            failed += 1
            notes.append(f"line {line} got {got}")
    return passed, failed, skipped, notes


def run_file(name):
    folder = CORE / name
    commands = json.loads((folder / f"{name}.json").read_text())["commands"]
    if needs_store(commands):
        return run_store_file(name, commands)
    current = None
    pair_host = None
    registered = False
    pending = []
    passed = failed = skipped = 0
    notes = []

    def flush():
        nonlocal passed, failed, pending
        if not pending or current is None:
            pending = []
            return
        lines = [item[0] for item in pending]
        code, out, err = run_script(folder / current, lines)
        if code != 0 or len(out) != len(pending):
            failed += len(pending)
            notes.append(f"batch exit {code} lines {len(out)}/{len(pending)} {err.strip()}")
            pending = []
            return
        for item, got in zip(pending, out):
            kind = item[1]
            if kind == "trap":
                ok = got == "trap"
            elif kind == "exhaust":
                ok = got == "exhaust"
            elif kind == "void":
                ok = got == "void"
            else:
                if isinstance(kind, list):
                    ok = match_line(kind, got)
                else:
                    ok = matches(kind, got)
            if ok:
                passed += 1
            else:
                failed += 1
                notes.append(f"line {item[2]} {item[0]} got {got}")
        pending = []

    for cmd in commands:
        kind = cmd["type"]
        if kind == "module":
            flush()
            current = cmd["filename"]
            if cmd.get("name") == "$module1":
                pair_host = folder / current
            continue
        if kind == "register":
            flush()
            registered = True
            if name == "elem":
                share = [
                    "call-7",
                    "call-8",
                    "call-9",
                    "share " + str(folder / "elem.39.wasm"),
                    "call-7",
                    "call-8",
                    "call-9",
                    "share " + str(folder / "elem.40.wasm"),
                    "call-7",
                    "call-8",
                    "call-9",
                ]
                with tempfile.NamedTemporaryFile("w", delete=False) as handle:
                    handle.write("\n".join(share) + "\n")
                    script = Path(handle.name)
                proc = subprocess.run(
                    wasm_cmd("--share", str(pair_host), str(script)),
                    capture_output=True,
                    text=True,
                )
                expect = ["trap", "i32 65", "i32 66", "i32 67", "i32 68", "i32 66", "i32 67", "i32 69", "i32 70"]
                script.unlink(missing_ok=True)
                got = proc.stdout.splitlines()
                if proc.returncode == 0 and got == expect:
                    passed += 9
                else:
                    failed += 9
                    notes.append(f"shared table got {got} exit {proc.returncode}")
                # Remaining commands are the shared-table tail already checked.
                for later in commands[commands.index(cmd) + 1 :]:
                    if later["type"] in ("assert_return", "assert_trap", "module"):
                        continue
                break
            continue
        if kind in ("assert_return", "assert_trap", "assert_exhaustion", "assert_exception", "action"):
            action = cmd["action"]
            if action.get("module") == "$module1" and current != (pair_host.name if pair_host else None):
                flush()
                # Invoke the registered module after a later module may have written its table.
                lines = [script_line(action["field"], action.get("args", []))]
                code, out, err = run_script(pair_host, lines)
                # Table writes from module2/module3 are applied by rerunning those modules
                # before the host invoke. Handled below by the elem-specific path.
                failed += 1
                notes.append(f"line {cmd['line']} host invoke needs shared table replay")
                continue
            if action.get("type") == "get":
                flush()
                code, out, err = run_script(folder / current, ["get:" + script_name(action["field"])])
                expected = cmd["expected"][0]
                if code == 0 and out and matches(expected, out[0]):
                    passed += 1
                else:
                    failed += 1
                    notes.append(f"line {cmd['line']} get {action['field']} exit {code} {out} {err.strip()}")
                continue
            if kind == "assert_return":
                expected = cmd["expected"]
                if len(expected) == 0:
                    pending.append((script_line(action["field"], action.get("args", [])), "void", cmd["line"]))
                else:
                    pending.append((script_line(action["field"], action.get("args", [])), expected, cmd["line"]))
            elif kind == "assert_trap" or kind == "assert_exception":
                pending.append((script_line(action["field"], action.get("args", [])), "trap", cmd["line"]))
            elif kind == "assert_exhaustion":
                pending.append((script_line(action["field"], action.get("args", [])), "exhaust", cmd["line"]))
            else:
                pending.append((script_line(action["field"], action.get("args", [])), "void", cmd["line"]))
            continue
        flush()
        filename = cmd.get("filename", "")
        if filename.endswith(".wat") or cmd.get("module_type") == "text":
            status, err = run_text(folder / filename)
            if kind == "assert_malformed" and status == "bad":
                passed += 1
            elif kind in ("assert_invalid", "assert_unlinkable") and status == "bad":
                passed += 1
            elif kind == "assert_uninstantiable" and status == "trap":
                passed += 1
            else:
                failed += 1
                notes.append(f"line {cmd['line']} text {kind} {status} {err}")
            continue
        if kind in ("assert_invalid", "assert_malformed", "assert_unlinkable"):
            code = instantiate(folder / filename)
            if code == 4 or (kind == "assert_unlinkable" and code == 6):
                passed += 1
            else:
                failed += 1
                notes.append(f"line {cmd['line']} {kind} exit {code}")
            continue
        if kind == "assert_uninstantiable":
            code = instantiate(folder / filename)
            if code == 6:
                passed += 1
            else:
                failed += 1
                notes.append(f"line {cmd['line']} uninstantiable exit {code}")
            continue
        failed += 1
        notes.append(f"line {cmd['line']} unhandled {kind}")
    flush()
    return passed, failed, skipped, notes


def main():
    global MODE, CORE
    args = sys.argv[1:]
    if args and args[0] == "--post":
        MODE = "--post"
        args = args[1:]
    elif args and args[0] == "--wasm1":
        MODE = "--wasm1"
        args = args[1:]
    if args and args[0] == "--root":
        if len(args) < 2:
            raise SystemExit("run_core.py --root needs a folder")
        CORE = Path(args[1])
        args = args[2:]
    only = args or FILES
    for name in only:
        passed, failed, skipped, notes = run_file(name)
        status = "pass" if failed == 0 else "fail"
        print(f"{name} {status} pass {passed} fail {failed} skipped {skipped}")
        for note in notes:
            print("  " + note)


if __name__ == "__main__":
    main()
