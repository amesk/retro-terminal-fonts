#!/usr/bin/env python3
"""Inspect character-generator ROMs and generate/validate BDF bitmap fonts."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zlib
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: top-level JSON value must be an object")
    return value


def load_profile(path: Path) -> dict[str, Any]:
    p = load_json(path)
    required = ("id", "name", "glyph_width", "glyph_height", "glyph_count",
                "bytes_per_glyph", "row_stride", "leftmost_bit", "bit_step")
    missing = [k for k in required if k not in p]
    if missing:
        raise ValueError(f"{path}: missing profile fields: {', '.join(missing)}")
    for key in ("glyph_width", "glyph_height", "glyph_count", "bytes_per_glyph",
                "row_stride", "leftmost_bit", "bit_step"):
        if not isinstance(p[key], int):
            raise ValueError(f"{path}: {key} must be an integer")
    if not (1 <= p["glyph_width"] <= 8 and p["glyph_height"] > 0
            and p["glyph_count"] > 0 and p["bytes_per_glyph"] > 0
            and p["row_stride"] > 0):
        raise ValueError(f"{path}: invalid dimensions or strides")
    if p["leftmost_bit"] not in range(8) or p["bit_step"] not in (-1, 1):
        raise ValueError(f"{path}: leftmost_bit must be 0..7 and bit_step must be -1 or 1")
    last_bit = p["leftmost_bit"] + (p["glyph_width"] - 1) * p["bit_step"]
    if last_bit not in range(8):
        raise ValueError(f"{path}: glyph width extends beyond a source byte")
    row_offset = p.get("row_offset", 0)
    if not isinstance(row_offset, int) or row_offset < 0:
        raise ValueError(f"{path}: row_offset must be a non-negative integer")
    if row_offset + (p["glyph_height"] - 1) * p["row_stride"] >= p["bytes_per_glyph"]:
        raise ValueError(f"{path}: rows extend beyond bytes_per_glyph")
    if p.get("advance_width", p["glyph_width"]) <= 0:
        raise ValueError(f"{path}: advance_width must be positive")
    return p


def glyph_bitmap(data: bytes, profile: dict[str, Any], index: int) -> list[list[int]]:
    if not 0 <= index < profile["glyph_count"]:
        raise ValueError(f"glyph index {index} outside profile range")
    base = index * profile["bytes_per_glyph"] + profile.get("row_offset", 0)
    rows = []
    for y in range(profile["glyph_height"]):
        byte = data[base + y * profile["row_stride"]]
        rows.append([
            (byte >> (profile["leftmost_bit"] + x * profile["bit_step"])) & 1
            for x in range(profile["glyph_width"])
        ])
    return rows


def parse_code(value: str) -> int:
    return int(value, 0) if value.lower().startswith(("0x", "+0x")) else int(value, 10)


def parse_unicode(value: Any) -> int:
    if isinstance(value, int):
        cp = value
    elif isinstance(value, str):
        match = re.fullmatch(r"U\+([0-9A-Fa-f]{1,6})", value.strip())
        cp = int(match.group(1), 16) if match else int(value, 0)
    else:
        raise ValueError(f"invalid Unicode value: {value!r}")
    if cp < 0 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
        raise ValueError(f"not a Unicode scalar value: {cp}")
    return cp


def load_mapping(path: Path | None, profile: dict[str, Any],
                 include_unmapped_pua: bool = False) -> dict[int, int]:
    mapping: dict[int, int] = {}
    if path:
        raw = load_json(path).get("mapping")
        if not isinstance(raw, dict):
            raise ValueError(f"{path}: expected an object named 'mapping'")
        for key, value in raw.items():
            code = parse_code(str(key))
            if not 0 <= code < profile["glyph_count"]:
                raise ValueError(f"{path}: device code {code} outside glyph range")
            mapping[code] = parse_unicode(value)
    if include_unmapped_pua:
        used = set(mapping.values())
        pua = 0xE000
        for code in range(profile["glyph_count"]):
            if code not in mapping:
                while pua in used and pua <= 0xF8FF:
                    pua += 1
                if pua > 0xF8FF:
                    raise ValueError("not enough BMP Private Use Area code points")
                mapping[code] = pua
                used.add(pua)
                pua += 1
    reverse: dict[int, int] = {}
    for code, cp in mapping.items():
        if cp in reverse:
            raise ValueError(f"duplicate Unicode mapping U+{cp:04X}: device codes {reverse[cp]} and {code}")
        reverse[cp] = code
    return mapping


def bdf_text(data: bytes, profile: dict[str, Any], mapping: dict[int, int]) -> str:
    name = re.sub(r"[^A-Za-z0-9_-]", "-", profile["id"])
    width, height = profile["glyph_width"], profile["glyph_height"]
    advance = profile.get("advance_width", width)
    ascent = profile.get("font_ascent", height)
    descent = profile.get("font_descent", 0)
    lines = [
        "STARTFONT 2.1",
        f"FONT -RetroTerminalFonts-{name}-Medium-R-Normal--{height}-{height * 10}-75-75-C-{advance}-ISO10646-1",
        f"SIZE {height} 75 75",
        f"FONTBOUNDINGBOX {width} {height} 0 0",
        "STARTPROPERTIES 4",
        f"FONT_ASCENT {ascent}",
        f"FONT_DESCENT {descent}",
        f"FAMILY_NAME \"{name}\"",
        "CHARSET_REGISTRY \"ISO10646\"",
        "ENDPROPERTIES",
        f"CHARS {len(mapping)}",
    ]
    for code, cp in sorted(mapping.items(), key=lambda item: item[1]):
        bitmap = glyph_bitmap(data, profile, code)
        lines.extend([
            f"STARTCHAR U{cp:04X}_CODE{code:02X}",
            f"ENCODING {cp}",
            f"SWIDTH {round(1000 * advance / height)} 0",
            f"DWIDTH {advance} 0",
            f"BBX {width} {height} 0 0",
            "BITMAP",
        ])
        for row in bitmap:
            value = 0
            for x, bit in enumerate(row):
                if bit:
                    value |= 1 << (7 - x)
            lines.append(f"{value:02X}")
        lines.append("ENDCHAR")
    lines.append("ENDFONT")
    return "\n".join(lines) + "\n"


def parse_bdf_bitmaps(path: Path) -> dict[int, list[str]]:
    result: dict[int, list[str]] = {}
    encoding = None
    in_bitmap = False
    rows: list[str] = []
    for line in path.read_text(encoding="ascii").splitlines():
        if line.startswith("STARTCHAR "):
            encoding, rows, in_bitmap = None, [], False
        elif line.startswith("ENCODING "):
            encoding = int(line.split()[1])
        elif line == "BITMAP":
            in_bitmap = True
        elif line == "ENDCHAR":
            if encoding is not None:
                result[encoding] = rows
            in_bitmap = False
        elif in_bitmap:
            rows.append(line.strip())
    return result


def command_inspect(args: argparse.Namespace) -> int:
    data = args.rom.read_bytes()
    expected = args.glyph_count * args.bytes_per_glyph
    print(f"file: {args.rom}")
    print(f"bytes: {len(data)}")
    print(f"expected_bytes: {expected}")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")
    print(f"crc32: {zlib.crc32(data) & 0xffffffff:08x}")
    if len(data) != expected:
        print("status: SIZE MISMATCH")
        return 2
    print("status: size OK")
    return 0


def command_bdf(args: argparse.Namespace) -> int:
    profile = load_profile(args.device)
    data = args.rom.read_bytes()
    expected = profile["glyph_count"] * profile["bytes_per_glyph"]
    if len(data) != expected:
        raise ValueError(f"ROM size is {len(data)} bytes; profile requires exactly {expected}")
    mapping = load_mapping(args.mapping, profile, args.include_unmapped_pua)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(bdf_text(data, profile, mapping), encoding="ascii")
    print(f"wrote {args.output} ({len(mapping)} glyphs)")
    return 0


def command_validate(args: argparse.Namespace) -> int:
    profile = load_profile(args.device)
    data = args.rom.read_bytes()
    expected = profile["glyph_count"] * profile["bytes_per_glyph"]
    if len(data) != expected:
        raise ValueError(f"ROM size is {len(data)} bytes; profile requires exactly {expected}")
    mapping = load_mapping(args.mapping, profile, args.include_unmapped_pua)
    actual = parse_bdf_bitmaps(args.bdf)
    errors = []
    for code, cp in mapping.items():
        expected_rows = []
        for row in glyph_bitmap(data, profile, code):
            value = sum(bit << (7 - x) for x, bit in enumerate(row))
            expected_rows.append(f"{value:02X}")
        if actual.get(cp) != expected_rows:
            errors.append(f"U+{cp:04X} (device code {code}): bitmap mismatch")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"OK: {len(mapping)} glyph bitmaps match source ROM")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect", help="report ROM size and checksums")
    inspect.add_argument("rom", type=Path)
    inspect.add_argument("--glyph-count", type=int, required=True)
    inspect.add_argument("--bytes-per-glyph", type=int, required=True)
    inspect.set_defaults(func=command_inspect)

    for name, help_text in (("bdf", "generate a BDF bitmap font"),
                            ("validate", "compare BDF glyphs with source ROM")):
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("rom", type=Path)
        cmd.add_argument("--device", type=Path, required=True)
        cmd.add_argument("--mapping", type=Path)
        cmd.add_argument("--include-unmapped-pua", action="store_true")
        if name == "bdf":
            cmd.add_argument("--output", type=Path, required=True)
            cmd.set_defaults(func=command_bdf)
        else:
            cmd.add_argument("--bdf", type=Path, required=True)
            cmd.set_defaults(func=command_validate)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
