# Building distributable fonts

The core project deliberately generates BDF itself so the ROM-to-bitmap
transformation is inspectable and testable. TTF/OTF conversion is a separate
optional step because it depends on FontForge.

## 1. Generate BDF

```bash
python tools/retrofonts.py bdf source.bin \
  --device devices/<device-id>/device.json \
  --mapping devices/<device-id>/mapping.json \
  --output build/<device-id>.bdf
```

For a diagnostic font that exposes unmapped device codes in the Unicode
Private Use Area, add `--include-unmapped-pua`. Do not publish those PUA
assignments as a canonical encoding.

## 2. Convert BDF to TTF

Install FontForge, then run:

```bash
fontforge -lang=py -script tools/fontforge_generate.py \
  build/<device-id>.bdf build/<device-id>.ttf
```

FontForge's BDF importer and generated font metrics should be checked in
multiple applications. A font file is not proof of exact terminal layout:
baseline placement, cell advance, line height, and renderer hinting differ
between font engines.

## 3. Convert TTF to WOFF2

Install FontTools with WOFF2 support:

```bash
python -m pip install fonttools brotli
python -m fontTools.ttLib.woff2 compress build/<device-id>.ttf
```

The resulting WOFF2 is suitable for browser integration. Keep BDF as the
reviewable bitmap interchange artifact and retain the exact source ROM and
profile checksums in the build report.

## 4. Browser integration

```css
@font-face {
  font-family: "RetroTerminal-VT52";
  src: url("./fonts/vt52.woff2") format("woff2");
  font-style: normal;
  font-weight: 400;
  font-display: block;
}

.terminal-vt52 {
  font-family: "RetroTerminal-VT52", monospace;
  font-weight: 400;
  font-synthesis: none;
}
```

For pixel-perfect emulation, disable canvas smoothing and render the original
bitmap directly. CSS font rendering can be affected by browser rasterization,
device-pixel ratio, hinting, and fractional positioning.
