#!/usr/bin/env python3
"""Build a Unicode-mapped WOFF2 font from the 15IE-00-013 character generator."""

from __future__ import annotations

import argparse
import hashlib
import json
import zlib
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
DEVICE = ROOT / "devices/elektronika-15ie-00-013"
ROM_HEX = DEVICE / "source/chargen-15ie.hex"
PROFILE = DEVICE / "device.json"
MAPPING = DEVICE / "mapping.json"

# One source pixel is 100 font units. The 7x8 glyph sits in an 8x11 cell:
# 1 px horizontal right bearing and 3 px vertical space below the bitmap.
PIXEL = 100
UPM = 1100
ADVANCE = 800
BASELINE = 300


def load_inputs():
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    mapping_json = json.loads(MAPPING.read_text(encoding="utf-8"))["mapping"]
    rom = bytes.fromhex(ROM_HEX.read_text(encoding="ascii"))
    if len(rom) != profile["glyph_count"] * profile["bytes_per_glyph"]:
        raise ValueError(f"ROM size mismatch: {len(rom)} bytes")
    sha1 = hashlib.sha1(rom).hexdigest()
    crc32 = f"{zlib.crc32(rom) & 0xffffffff:08x}"
    expected = profile["source"]
    if sha1 != expected["sha1"] or crc32 != expected["crc32"]:
        raise ValueError(
            f"ROM checksum mismatch: SHA1={sha1}, CRC32={crc32}; "
            f"expected SHA1={expected['sha1']}, CRC32={expected['crc32']}"
        )
    mapping = {int(code): int(value[2:], 16) for code, value in mapping_json.items()}
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("Unicode mapping contains duplicate code points")
    return rom, mapping, sha1, crc32


def bitmap(rom: bytes, index: int) -> list[list[int]]:
    start = index * 8
    return [
        [(rom[start + row] >> (7 - x)) & 1 for x in range(7)]
        for row in range(8)
    ]


def rectangle(pen: TTGlyphPen, x0: int, y0: int, x1: int, y1: int):
    pen.moveTo((x0, y0))
    pen.lineTo((x0, y1))
    pen.lineTo((x1, y1))
    pen.lineTo((x1, y0))
    pen.closePath()


def make_glyph(rows: list[list[int]] | None, notdef: bool = False):
    pen = TTGlyphPen(None)
    if notdef:
        rectangle(pen, 40, BASELINE + 40, 660, BASELINE + 760)
        rectangle(pen, 140, BASELINE + 140, 560, BASELINE + 660)
    elif rows is not None:
        for y, row in enumerate(rows):
            for x, bit in enumerate(row):
                if bit:
                    x0 = x * PIXEL
                    y0 = BASELINE + (7 - y) * PIXEL
                    rectangle(pen, x0, y0, x0 + PIXEL, y0 + PIXEL)
    return pen.glyph()


def build(output_dir: Path):
    rom, mapping, sha1, crc32 = load_inputs()
    output_dir.mkdir(parents=True, exist_ok=True)

    cps = sorted(mapping.values())
    cp_to_code = {cp: code for code, cp in mapping.items()}
    glyph_names = [".notdef"]
    for cp in cps:
        glyph_names.append("space" if cp == 0x20 else f"uni{cp:04X}")
    cmap = {
        cp: ("space" if cp == 0x20 else f"uni{cp:04X}")
        for cp in cps
    }

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_names)
    fb.setupCharacterMap(cmap)

    glyf = {".notdef": make_glyph(None, notdef=True)}
    hmtx = {".notdef": (ADVANCE, 0)}
    for cp in cps:
        code = cp_to_code[cp]
        name = "space" if cp == 0x20 else f"uni{cp:04X}"
        glyf[name] = make_glyph(bitmap(rom, code))
        hmtx[name] = (ADVANCE, 0)

    fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics(hmtx)
    fb.setupHorizontalHeader(ascent=800, descent=-300)
    fb.setupNameTable({
        "familyName": "Elektronika 15IE-00-013",
        "styleName": "Regular",
        "uniqueFontIdentifier": "RetroTerminalFonts:Elektronika15IE00013:1.0",
        "fullName": "Elektronika 15IE-00-013",
        "psName": "Elektronika15IE00013",
        "version": "Version 1.0",
    })
    fb.setupOS2(
        sTypoAscender=800,
        sTypoDescender=-300,
        sTypoLineGap=0,
        usWinAscent=1100,
        usWinDescent=0,
        sxHeight=500,
        sCapHeight=700,
        usWeightClass=400,
        usWidthClass=5,
    )
    fb.setupPost()
    fb.setupMaxp()
    font = fb.font
    font["head"].created = 2082844800
    font["head"].modified = 2082844800
    font["head"].lowestRecPPEM = 8
    font["hhea"].lineGap = 0

    ttf_path = output_dir / "Elektronika-15IE-00-013.ttf"
    woff2_path = output_dir / "Elektronika-15IE-00-013.woff2"
    font.save(ttf_path)
    font.flavor = "woff2"
    font.save(woff2_path)

    # Re-open both outputs and validate their Unicode cmap and fixed cell metrics.
    for path in (ttf_path, woff2_path):
        check = TTFont(path)
        check_cmap = check.getBestCmap()
        if set(check_cmap) != set(cps):
            raise ValueError(f"{path.name}: cmap differs from source mapping")
        if any(check["hmtx"].metrics[glyph][0] != ADVANCE for glyph in check.getGlyphOrder()):
            raise ValueError(f"{path.name}: non-uniform advance width")
        check.close()

    report = {
        "device": "Elektronika 15IE-00-013",
        "font_family": "Elektronika 15IE-00-013",
        "glyph_count": len(cps),
        "cell": {"width": 8, "height": 11, "bitmap": "7x8", "pixel_units": PIXEL},
        "unicode_mapping": "KOI-7 N0-compatible Latin + KOI-7 N1 Cyrillic",
        "source_bytes": len(rom),
        "source_sha1": sha1,
        "source_crc32": crc32,
        "ttf": ttf_path.name,
        "woff2": woff2_path.name,
    }
    (output_dir / "build-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "build/15ie")
    args = parser.parse_args()
    build(args.output_dir)


if __name__ == "__main__":
    main()
