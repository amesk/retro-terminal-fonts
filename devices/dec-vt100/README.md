# DEC VT100 character-generator font

This profile builds a WOFF2 font from the original DEC VT100 character-generator
ROM, part number **23-018E2** (2 KiB).

## Source and verification

The binary dump is taken from the PCjs preservation repository at a pinned
revision:

- [ROM file](https://github.com/jeffpar/pcjs/blob/ffcc26112e04bff94fb44760b8cc4a9e307b2ae4/machines/dec/vt100/rom/23-018E2.bin)
- [PCjs VT100 ROM notes](https://www.pcjs.org/machines/dec/vt100/rom/)
- DEC part number and checksum are independently listed by MAME's VT100 driver.

The build refuses a ROM whose size or checksums differ from the documented dump:
- Size: 2048 bytes
- CRC32: `6958458b`
- SHA-1: `103429674fc01c215bbc2c91962ae99231f8ae53`

Each character occupies 16 ROM bytes; the first 10 are the active scan lines.
Each scan line contains eight pixels, emitted most-significant bit first.
The font maps printable ASCII U+0020–U+007E. Control codes are not glyphs.

## VT100 display circuitry caveat

The WOFF2 preserves the raw character-generator bitmap. A real VT100 adds
video-circuit behavior that a static font cannot express: the last ROM pixel
may be replicated into the inter-character gap for horizontal rules, and the
dot stretcher thickens vertical strokes. The terminal also has a different
effective cell width in 80- and 132-column modes. Those effects should remain
in the emulator's rendering layer rather than being baked into this base font.

The font uses a 10-unit advance: eight ROM pixel columns plus the nominal
two-pixel cell gap. It does not claim to emulate CRT phosphor, scan timing,
underline/reverse-video attributes, or AVO alternate character sets.

## Build

```bash
python -m pip install fonttools brotli
python tools/build_vt100_font.py --output-dir dist/vt100
```

Outputs:
- `DEC-VT100.ttf`
- `DEC-VT100.woff2`

## CSS

```css
@font-face {
  font-family: "DECVT100";
  src: url("./fonts/DEC-VT100.woff2") format("woff2");
  font-display: block;
}

.terminal-vt100 {
  font-family: "DECVT100", monospace;
  font-synthesis: none;
  line-height: 1;
}
```
