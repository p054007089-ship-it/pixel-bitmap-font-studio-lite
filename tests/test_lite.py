#!/usr/bin/env python3
"""Tests for the free Lite pack: bmfont_lint.py and the two bundled CC0 pixel fonts. Python 3.9+ stdlib only.

Run from the repo root:   python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import bmfont_lint as lint  # noqa: E402

FONT_SLUGS = ["arcade_5x7_crisp", "dungeon_6x8_bold"]


def png_alpha_values(path: Path) -> set[int]:
    data = path.read_bytes()
    pos, idat, w, h = 8, b"", 0, 0
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        tag, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n]
        if tag == b"IHDR":
            w, h = struct.unpack(">II", body[:8])
        elif tag == b"IDAT":
            idat += body
        pos += 12 + n
    raw = zlib.decompress(idat)
    stride = 1 + w * 4
    return {raw[y * stride + 1 + x * 4 + 3] for y in range(h) for x in range(w)}


class TestBundledFonts(unittest.TestCase):
    def test_two_fonts_have_all_95_printable_ascii_glyphs_and_binary_alpha(self) -> None:
        for slug in FONT_SLUGS:
            d = ROOT / "fonts"
            text = (d / f"{slug}.fnt").read_text(encoding="utf-8")
            ids = sorted(int(lint.parse_kv(ln)["id"]) for ln in text.splitlines() if ln.startswith("char "))
            self.assertEqual(ids, list(range(32, 127)), slug)
            self.assertTrue(png_alpha_values(d / f"{slug}.png") <= {0, 255}, slug)
            meta = json.loads((d / f"{slug}.json").read_text(encoding="utf-8"))
            self.assertEqual(len(meta["glyphs"]), 95)

    def test_bundled_fonts_lint_clean_and_are_different(self) -> None:
        for slug in FONT_SLUGS:
            self.assertEqual(lint.lint_fnt(ROOT / "fonts" / f"{slug}.fnt"), [], slug)
        a = (ROOT / "fonts" / f"{FONT_SLUGS[0]}.png").read_bytes()
        b = (ROOT / "fonts" / f"{FONT_SLUGS[1]}.png").read_bytes()
        self.assertNotEqual(a, b)


class TestLinterRules(unittest.TestCase):
    def codes_for(self, mutate) -> set[str]:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            shutil.copy(ROOT / "fonts" / "arcade_5x7_crisp.png", d)
            fnt = d / "arcade_5x7_crisp.fnt"
            fnt.write_text(mutate((ROOT / "fonts" / "arcade_5x7_crisp.fnt").read_text(encoding="utf-8")), encoding="utf-8")
            return {x["code"] for x in lint.lint_fnt(fnt)}

    def test_each_rule_fires(self) -> None:
        self.assertEqual(self.codes_for(lambda t: t), set())
        self.assertIn("ATLAS_SIZE_MISMATCH", self.codes_for(lambda t: t.replace("scaleW=112", "scaleW=64")))
        self.assertIn("CHAR_COUNT_MISMATCH", self.codes_for(lambda t: t.replace("chars count=95", "chars count=3")))
        self.assertIn("DUPLICATE_ID", self.codes_for(lambda t: t.replace("char id=66 ", "char id=65 ", 1)))
        self.assertIn("RECT_OUT_OF_ATLAS", self.codes_for(lambda t: t.replace("char id=33 x=8 y=1", "char id=33 x=800 y=1", 1)))
        self.assertIn("RECT_OVERLAP", self.codes_for(lambda t: t.replace("char id=34 x=15 y=1", "char id=34 x=8 y=1", 1)))
        self.assertIn("NEGATIVE_ADVANCE", self.codes_for(lambda t: t.replace("xadvance=4 page=0", "xadvance=-1 page=0", 1)))
        self.assertIn("NO_COMMON", self.codes_for(lambda t: "nonsense\n"))
        self.assertIn("MISSING_ASCII", self.codes_for(lambda t: "\n".join(l for l in t.splitlines() if not l.startswith("char id=90 ")).replace("chars count=95", "chars count=94") + "\n"))

    def test_cli_exit_codes(self) -> None:
        tool = ROOT / "bmfont_lint.py"
        ok = subprocess.run([sys.executable, str(tool), str(ROOT / "fonts")], capture_output=True, text=True)
        none = subprocess.run([sys.executable, str(tool), str(ROOT / "nothing.fnt")], capture_output=True, text=True)
        self.assertEqual((ok.returncode, none.returncode), (0, 2))


class TestLiteStaysLite(unittest.TestCase):
    def test_no_generator_or_pro_code_in_lite(self) -> None:
        text = "".join(p.read_text(encoding="utf-8") for p in ROOT.glob("*.py"))
        for pro_only in ["BASE_ROWS", "def png_bytes", "def build_font", "t_bold", "outline_font", "label_settings_tres", "ImportPixelBitmapFont"]:
            self.assertNotIn(pro_only, text)


if __name__ == "__main__":
    unittest.main()
