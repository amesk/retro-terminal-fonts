#!/usr/bin/env python3
"""Build a WOFF2 font from the independently scanned DEC VT52 character ROM.

The ROM dump is fetched from a pinned upstream revision. The source project is
MIT-licensed; see the device README for provenance and limitations.
"""
from __future__ import annotations

import argparse
import urllib.request
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

SOURCE_URL = (
    "https://raw.githubusercontent.com/fritzm/vt52/"
    "b1955fdc316304cd34f668866d8dc8ca0745af99/data/vt52rom.dat"
)
UPSTREAM_LICENSE = "https://github.com/fritzm/vt52/blob/master/LICENSE"


def load_rom(path: Path | None) -> list[int]:
    if path is None:
        request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "retro-terminal-fonts"})
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read().decode("ascii")
    else:
        raw = path.read_text(encoding="ascii")
    words = raw.split()
    if len(words) != 1024:
        raise ValueError(f"Expected 1024 octal ROM words, got {len(words)}")
    # The upstream dump is active-low; upstream's converter applies ~d & 0x7f.
    return [(~int(word, 8)) & 0x7F for word in words]


def glyph_from_rows(rows: list[int], scale: int = 100):
    pen = TTGlyphPen(None)
    # Seven active pixel columns, eight scan rows. Bit 0 is the leftmost pixel.
    for row_index, bits in enumerate(rows):
        y0 = (7 - row_index) * scale
        for col in range(7):
            if bits & (1 << col):
                x0 = col * scale
                pen.moveTo((x0, y0))
                pen.lineTo((x0 + scale, y0))
                pen.lineTo((x0 + scale, y0 + scale))
                pen.lineTo((x0, y0 + scale))
                pen.closePath()
    return pen.glyph()


def build_font(rom: list[int], output: Path) -> None:
    fb = FontBuilder(1000, isTTF=True)
    glyph_order = [".notdef"] + [f"uni{cp:04X}" for cp in range(32, 127)]
    fb.setupGlyphOrder(glyph_order)

    glyphs = {".notdef": TTGlyphPen(None).glyph()}
    metrics = {".notdef": (800, 0)}
    for cp in range(32, 127):
        rows = rom[cp * 8:(cp + 1) * 8]
        name = f"uni{cp:04X}"
        glyphs[name] = glyph_from_rows(rows)
        metrics[name] = (800, 0)

    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-100)
    fb.setupCharacterMap({cp: f"uni{cp:04X}" for cp in range(32, 127)})
    fb.setupNameTable({
        "familyName": "DEC VT52",
        "styleName": "Regular",
        "uniqueFontIdentifier": "RetroTerminalFonts-DEC-VT52-1.0",
        "fullName": "DEC VT52 Character Generator",
        "psName": "DECVT52-CharacterGenerator",
        "version": "Version 1.0",
    })
    fb.setupOS2(
        sTypoAscender=900, sTypoDescender=-100, usWinAscent=900,
        usWinDescent=100, sxHeight=500, sCapHeight=700,
        usWeightClass=400, usWidthClass=5,
    )
    fb.setupPost()
    fb.setupMaxp()
    output.parent.mkdir(parents=True, exist_ok=True)
    fb.save(output)
    # Convert the generated TrueType outlines to WOFF2 in place.
    from fontTools.ttLib import TTFont
    font = TTFont(output)
    font.flavor = "woff2"
    woff2 = output.with_suffix(".woff2")
    font.save(woff2)
    print(f"Built {woff2} ({woff2.stat().st_size} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rom", type=Path, help="local 1024-word octal dump")
    parser.add_argument("--output-dir", type=Path, default=Path("dist/vt52"))
    args = parser.parse_args()
    build_font(load_rom(args.rom), args.output_dir / "DEC-VT52.ttf")


if __name__ == "__main__":
    main()
