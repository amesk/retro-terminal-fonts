# DEC VT52 character-generator font

This profile reconstructs the original DEC VT52 7-bit ASCII character generator
as a browser-ready WOFF2 font.

## Source and provenance

The bitmap source is the 1K x 8 character-generator ROM dump in
[fritzm/vt52](https://github.com/fritzm/vt52), acquired by its author by
electrically scanning a VT52 character-generator board with an FPGA. The dump
is pinned to upstream commit
[b1955fd](https://github.com/fritzm/vt52/commit/b1955fdc316304cd34f668866d8dc8ca0745af99).
The upstream repository includes an MIT license
([LICENSE](https://github.com/fritzm/vt52/blob/master/LICENSE)).

The dump contains 128 character slots, each eight scan rows. The upstream
conversion code documents the active-low polarity and masks the data to seven
pixel columns. This build maps printable ASCII U+0020–U+007E to their matching
ROM slots. Control codes are not exposed as Unicode characters.

## Build

```bash
python -m pip install fonttools brotli
python tools/build_vt52_font.py --output-dir dist/vt52
```

Outputs:
- `DEC-VT52.ttf`
- `DEC-VT52.woff2`

The font uses a fixed 8-cell advance with the original 7x8 bitmap glyphs.
Browser rendering cannot reproduce CRT phosphor, scan behavior, or the
terminal's 80x24 raster timing; those remain emulator presentation concerns.

## CSS

```css
@font-face {
  font-family: "DECVT52";
  src: url("./fonts/DEC-VT52.woff2") format("woff2");
  font-display: block;
}

.terminal-vt52 {
  font-family: "DECVT52", monospace;
  font-synthesis: none;
  line-height: 1;
}
```
