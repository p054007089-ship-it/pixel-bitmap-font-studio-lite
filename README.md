# Pixel Bitmap Font Studio Lite — 2 Free CC0 Pixel Fonts + BMFont Linter

[![License: CC0-1.0 / MIT](https://img.shields.io/badge/License-CC0_Fonts_%7C_MIT_Code-brightgreen.svg)](LICENSE)
[![Python: 3.9+ stdlib](https://img.shields.io/badge/Python-3.9%2B_zero_deps-blue.svg)](#quick-start)

Two crisp, **zero-AI-art CC0 1.0 pixel bitmap fonts** (full printable ASCII `32-126`, binary-alpha PNG atlas + AngelCode `.fnt` + JSON metrics) plus a zero-dependency Python BMFont validator (`bmfont_lint.py`).

<p align="center">
  <strong><a href="https://p054007089.itch.io/pixel-bitmap-font-studio" target="_blank" rel="noopener">▶ Edit Glyphs Live in the Free Browser Studio on itch.io</a></strong>
  &nbsp;&middot;&nbsp;
  <a href="https://hocheung5.gumroad.com/l/pixel-bitmap-font-studio/LAUNCH" target="_blank" rel="noopener">Pro Pack: 10 CC0 Fonts + Clean/Outlined + Godot 4/Unity + Offline Studio ($4.99 w/ Code LAUNCH, Reg. $6.99)</a>
</p>

<p align="center">
  <a href="https://p054007089.itch.io/pixel-bitmap-font-studio" target="_blank" rel="noopener">
    <img src="https://img.itch.zone/aW1nLzM1MDIwOTA5LmdpZg==/original/CNYUNh.gif" alt="Pixel Bitmap Font Studio live preview" width="630" />
  </a>
</p>

## Quick Start

```bash
python3 bmfont_lint.py path/to/font.fnt
```

## Lite (Free) vs. Optional Pro Pack

| Capability | Lite (this repo) | [Pro Pack ($4.99 w/ `LAUNCH`, Reg. $6.99)](https://hocheung5.gumroad.com/l/pixel-bitmap-font-studio/LAUNCH) |
| :--- | :---: | :---: |
| 2 CC0 pixel fonts (PNG + `.fnt` + JSON) + `bmfont_lint.py` | Included | Included |
| **10 pixel bitmap style variants** (ASCII `32-126`, clean + **1px outlined PNG**) | — | **Included** |
| **AngelCode BMFont `.fnt` text + XML** + CLI (`bitmapfont_cli.py`) | — | **Included** |
| 10 Godot 4 `LabelSettings` `.tres` + `pixel_font_applier.gd` + Unity `ImportPixelBitmapFont.cs` | — | **Included** |
| Offline Pro HTML Glyph Editor + 15 automated tests | Browser 2-font demo | **Included** |

## Honest Scope

All 10 pixel bitmap styles are derived deterministically from one original hand-drawn `5x8` base alphabet (distinct rendered bitmaps and metrics, not 10 independent hand-lettered typefaces; zero generative AI art, CC0 1.0). Engine helpers follow documented Godot 4 and Unity specifications and are verified via automated glyph, binary-alpha, and BMFont-parse tests (not executed inside a live editor binary). AI coding and documentation assistants were used during authoring.
