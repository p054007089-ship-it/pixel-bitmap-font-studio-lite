#!/usr/bin/env python3
"""
bmfont_lint.py - free MIT validator for AngelCode BMFont text (.fnt) files and their PNG atlas (Python 3.9+, stdlib only).

    python3 bmfont_lint.py fonts/arcade_5x7_crisp.fnt
    python3 bmfont_lint.py fonts/ --json

Checks: page file exists, atlas size matches scaleW/scaleH, declared char count, duplicate ids, rectangles outside the atlas,
overlapping rectangles, base/lineHeight sanity, negative advances and missing printable ASCII (warning).
Exit code: 0 = no errors, 1 = errors found, 2 = usage / file problem.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path
from typing import Any


def parse_kv(line: str) -> dict[str, str]:
    out: dict[str, str] = {}
    cur, inq, parts = "", False, []
    for ch in line:
        if ch == '"':
            inq = not inq
        if ch == " " and not inq:
            if cur:
                parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        parts.append(cur)
    for p in parts[1:]:
        if "=" in p:
            k, v = p.split("=", 1)
            out[k] = v.strip('"')
    return out


def png_size(path: Path) -> tuple[int, int] | None:
    try:
        head = path.read_bytes()[:24]
    except OSError:
        return None
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def _f(sev: str, code: str, msg: str) -> dict[str, str]:
    return {"severity": sev, "code": code, "message": msg}


def lint_fnt(path: Path) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        return [_f("error", "UNREADABLE", f"Cannot read file: {exc}")]
    common = page = None
    chars: list[dict[str, str]] = []
    declared = None
    for ln in lines:
        if ln.startswith("common "):
            common = parse_kv(ln)
        elif ln.startswith("page "):
            page = parse_kv(ln)
        elif ln.startswith("chars "):
            declared = int(parse_kv(ln).get("count", "-1"))
        elif ln.startswith("char "):
            chars.append(parse_kv(ln))
    if common is None:
        return [_f("error", "NO_COMMON", "Missing 'common' line.")]
    if page is None:
        out.append(_f("error", "NO_PAGE", "Missing 'page' line."))
    sw, sh = int(common.get("scaleW", 0)), int(common.get("scaleH", 0))
    if int(common.get("base", 0)) > int(common.get("lineHeight", 0)):
        out.append(_f("error", "BASE_ABOVE_LINEHEIGHT", "base is larger than lineHeight."))
    if page is not None:
        png = path.parent / page.get("file", "")
        size = png_size(png)
        if size is None:
            out.append(_f("error", "PAGE_FILE_MISSING", f"Atlas '{page.get('file')}' is missing or not a PNG."))
        elif size != (sw, sh):
            out.append(_f("error", "ATLAS_SIZE_MISMATCH", f"PNG is {size[0]}x{size[1]} but scaleW/scaleH say {sw}x{sh}."))
    if declared is not None and declared != len(chars):
        out.append(_f("error", "CHAR_COUNT_MISMATCH", f"'chars count={declared}' but {len(chars)} char lines found."))
    seen: set[int] = set()
    rects: list[tuple[int, int, int, int, int]] = []
    for c in chars:
        cid = int(c["id"])
        if cid in seen:
            out.append(_f("error", "DUPLICATE_ID", f"Character id {cid} is defined twice."))
        seen.add(cid)
        x, y, w, h, adv = int(c["x"]), int(c["y"]), int(c["width"]), int(c["height"]), int(c["xadvance"])
        if x < 0 or y < 0 or x + w > sw or y + h > sh:
            out.append(_f("error", "RECT_OUT_OF_ATLAS", f"Character {cid} rectangle ({x},{y},{w},{h}) leaves the {sw}x{sh} atlas."))
        if adv < 0:
            out.append(_f("error", "NEGATIVE_ADVANCE", f"Character {cid} has a negative xadvance."))
        if w > 0 and h > 0:
            rects.append((cid, x, y, x + w, y + h))
    for i, a in enumerate(rects):
        for b in rects[i + 1:]:
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                out.append(_f("error", "RECT_OVERLAP", f"Characters {a[0]} and {b[0]} overlap in the atlas."))
    missing = [i for i in range(32, 127) if i not in seen]
    if missing:
        out.append(_f("warning", "MISSING_ASCII", f"{len(missing)} printable ASCII character(s) missing, first: {missing[0]}."))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate BMFont text (.fnt) files and their PNG atlas")
    ap.add_argument("path", help="A .fnt file or a folder (searched recursively)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    p = Path(args.path)
    files = sorted(p.rglob("*.fnt")) if p.is_dir() else [p]
    if not files or not all(f.is_file() for f in files):
        print(f"No .fnt file found: {args.path}", file=sys.stderr)
        return 2
    results: dict[str, Any] = {}
    code = 0
    for f in files:
        findings = lint_fnt(f)
        errs = sum(1 for x in findings if x["severity"] == "error")
        results[str(f)] = {"errors": errs, "warnings": len(findings) - errs, "clean": errs == 0, "findings": findings}
        if errs:
            code = 1
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for name, r in results.items():
            print(f"{name}: {r['errors']} error(s), {r['warnings']} warning(s)")
            for x in r["findings"]:
                print(f"  {x['severity'].upper():7} {x['code']}: {x['message']}")
    return code


if __name__ == "__main__":
    sys.exit(main())
