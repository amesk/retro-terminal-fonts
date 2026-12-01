#!/usr/bin/env python3
"""Build a browser font from DEC VT100 character-generator ROM 23-018E2."""
from __future__ import annotations

import argparse
import hashlib
import urllib.request
import zlib
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

SOURCE_URL = (
    "https://raw.githubusercontent.com/jeffpar/pcjs/"
    "ffcc26112e04bff94fb44760b8cc4a9e307b2ae4/"
    "machines/dec/vt100/rom/23-018E2.bin"
)
EXPECTED_SIZE = 2048
EXPECTED_CRC32 = "6958458b"
EXPECTED_SHA1 = "103429674fc01c215bbc2c91962ae99231f8ae53"


def load_rom(path: Path | None = None) -> bytes:
    if path is None:
        request = urllib.request.Request(
            SOURCE_URL, headers={"User-Agent": "retro-terminal-fonts"}
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read()
    else:
        data = path.read_bytes()

    if len(data) != EXPECTED_SIZE:
        raise ValueError(f"Expected {EXPECTED_SIZE} ROM bytes, got {len(data)}")
    crc = f"{zlib.crc32(data) & 0xffffffff:08x}"
    sha1 = hashlib.sha1(data).hexdigest()
    if crc != EXPECTED_CRC32 or sha1 != EXPECTED_SHA1:
        raise ValueError(
            "ROM checksum mismatch: "
            f"CRC32={crc} SHA1={sha1}"
        )
    return data


def make_glyph(rows: bytes, pixel: int = 100):
    pen = TTGlyphPen(None)
    # ROM pixels are serialized MSB first, left to right.
    for row, bits in enumerate(rows):
        y0 = (9 - row) * pixel
        for col in range(8):
            if bits & (1 << (7 - col)):
                x0 = col * pixel
                pen.moveTo((x0, y0))
                pen.lineTo((x0 + pixel, y0))
                pen.lineTo((x0 + pixel, y0 + pixel))
                pen.lineTo((x0, y0 + pixel))
                pen.closePath()
    return pen.glyph()


def build_font(rom: bytes, output: Path) -> Path:
    fb = FontBuilder(1000, isTTF=True)
    order = [".notdef"] + [f"uni{cp:04X}" for cp in range(32, 127)]
    fb.setupGlyphOrder(order)

    glyphs = {".notdef": TTGlyphPen(None).glyph()}
    metrics = {".notdef": (1000, 0)}
    cmap = {}
    for cp in range(32, 127):
        start = cp * 16
        rows = rom[start:start + 10]  # 10 active scans in each 16-byte slot
        name = f"uni{cp:04X}"
        glyphs[name] = make_glyph(rows)
        metrics[name] = (1000, 0)  # 8 ROM pixels + 2-cell-pixel advance gap
        cmap[cp] = name

    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1000, descent=0)
    fb.setupCharacterMap(cmap)
    fb.setupNameTable({
        "familyName": "DEC VT100",
        "styleName": "Regular",
        "uniqueFontIdentifier": "RetroTerminalFonts-DEC-VT100-1.0",
        "fullName": "DEC VT100 Character Generator",
        "psName": "DECVT100-CharacterGenerator",
        "version": "Version 1.0",
    })
    fb.setupOS2(
        sTypoAscender=1000, sTypoDescender=0, usWinAscent=1000,
        usWinDescent=0, sxHeight=500, sCapHeight=700,
        usWeightClass=400, usWidthClass=5,
    )
    fb.setupPost()
    fb.setupMaxp()

    output.parent.mkdir(parents=True, exist_ok=True)
    fb.save(output)
    font = TTFont(output)
    font.flavor = "woff2"
    woff2 = output.with_suffix(".woff2")
    font.save(woff2)
    print(
        f"Built {woff2} ({woff2.stat().st_size} bytes); "
        f"ROM CRC32={EXPECTED_CRC32}, SHA1={EXPECTED_SHA1}"
    )
    return woff2


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rom", type=Path, help="local 2 KiB 23-018E2 ROM dump")
    parser.add_argument("--output-dir", type=Path, default=Path("dist/vt100"))
    args = parser.parse_args()
    build_font(load_rom(args.rom), args.output_dir / "DEC-VT100.ttf")


if __name__ == "__main__":
    main()
