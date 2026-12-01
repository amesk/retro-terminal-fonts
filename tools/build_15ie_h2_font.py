#!/usr/bin/env python3
"""Build the Elektronika 15IE-00-013 font with the historical KOI-7 N2 mapping."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont

import build_15ie_font as base

ROOT = Path(__file__).resolve().parents[1]
DEVICE = ROOT / "devices/elektronika-15ie-00-013"
MAPPING = DEVICE / "mapping-koi7-h2.json"

UPM = base.UPM
ADVANCE = base.ADVANCE


def load_mapping():
    data = json.loads(MAPPING.read_text(encoding="utf-8"))["mapping"]
    mapping = {int(code): int(value[2:], 16) for code, value in data.items()}
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("KOI-7 N2 mapping contains duplicate Unicode code points")
    expected_codes = set(range(0x20, 0x7F))
    if set(mapping) != expected_codes:
        raise ValueError("KOI-7 N2 mapping must cover printable codes 0x20-0x7E")
    return mapping


def build(output_dir: Path):
    rom, _, sha1, crc32 = base.load_inputs()
    mapping = load_mapping()
    output_dir.mkdir(parents=True, exist_ok=True)

    cps = sorted(mapping.values())
    cp_to_code = {cp: code for code, cp in mapping.items()}
    glyph_names = [".notdef"] + [
        "space" if cp == 0x20 else f"uni{cp:04X}" for cp in cps
    ]
    cmap = {
        cp: ("space" if cp == 0x20 else f"uni{cp:04X}") for cp in cps
    }

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_names)
    fb.setupCharacterMap(cmap)

    glyf = {".notdef": base.make_glyph(None, notdef=True)}
    hmtx = {".notdef": (ADVANCE, 0)}
    for cp in cps:
        code = cp_to_code[cp]
        name = "space" if cp == 0x20 else f"uni{cp:04X}"
        # N2 uses the Latin ROM bank for 0x20-0x5F and the
        # corresponding uppercase Cyrillic bank positions for 0x60-0x7E.
        rom_index = code if code < 0x60 else code + 0x80
        glyf[name] = base.make_glyph(base.bitmap(rom, rom_index))
        hmtx[name] = (ADVANCE, 0)

    fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics(hmtx)
    fb.setupHorizontalHeader(ascent=800, descent=-300)
    fb.setupNameTable({
        "familyName": "Elektronika 15IE-00-013 KOI-7 N2",
        "styleName": "Regular",
        "uniqueFontIdentifier": "RetroTerminalFonts:Elektronika15IE00013:KOI7N2:1.0",
        "fullName": "Elektronika 15IE-00-013 KOI-7 N2",
        "psName": "Elektronika15IE00013KOI7N2",
        "version": "Version 1.0",
    })
    fb.setupOS2(
        sTypoAscender=800, sTypoDescender=-300, sTypoLineGap=0,
        usWinAscent=1100, usWinDescent=0, sxHeight=500, sCapHeight=700,
        usWeightClass=400, usWidthClass=5,
    )
    fb.setupPost()
    fb.setupMaxp()
    font = fb.font
    font["head"].created = 2082844800
    font["head"].modified = 2082844800
    font["head"].lowestRecPPEM = 8
    font["hhea"].lineGap = 0

    stem = "Elektronika-15IE-00-013-KOI7-H2"
    ttf_path = output_dir / f"{stem}.ttf"
    woff2_path = output_dir / f"{stem}.woff2"
    font.save(ttf_path)
    font.flavor = "woff2"
    font.save(woff2_path)

    for path in (ttf_path, woff2_path):
        check = TTFont(path)
        if set(check.getBestCmap()) != set(cps):
            raise ValueError(f"{path.name}: cmap differs from KOI-7 N2 mapping")
        if any(check["hmtx"].metrics[g][0] != ADVANCE for g in check.getGlyphOrder()):
            raise ValueError(f"{path.name}: non-uniform advance width")
        check.close()

    report = {
        "device": "Elektronika 15IE-00-013",
        "encoding": "KOI-7 N2",
        "font_family": "Elektronika 15IE-00-013 KOI-7 N2",
        "glyph_count": len(cps),
        "cell": {"width": 8, "height": 11, "bitmap": "7x8", "pixel_units": 100},
        "unicode_mapping": "KOI-7 N2: Latin/N0-compatible 0x20-0x5F; uppercase Cyrillic 0x60-0x7E",
        "source_bytes": len(rom),
        "source_sha1": sha1,
        "source_crc32": crc32,
        "ttf": ttf_path.name,
        "woff2": woff2_path.name,
    }
    (output_dir / "build-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "build/15ie-h2")
    args = parser.parse_args()
    build(args.output_dir)


if __name__ == "__main__":
    main()
