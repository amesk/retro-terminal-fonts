# Device and mapping formats

A device profile is JSON. It describes byte layout only; it does not assert a
character encoding or Unicode meaning.

Example (synthetic 8x8 layout):

```json
{
  "id": "example-8x8",
  "name": "Example synthetic 8x8 character generator",
  "glyph_width": 8,
  "glyph_height": 8,
  "glyph_count": 2,
  "bytes_per_glyph": 8,
  "row_stride": 1,
  "row_offset": 0,
  "leftmost_bit": 7,
  "bit_step": -1,
  "advance_width": 8,
  "font_ascent": 8,
  "font_descent": 0,
  "source": {
    "description": "Synthetic test fixture; not a historical ROM",
    "url": null,
    "part_number": null,
    "license": "CC0-1.0"
  }
}
```

Fields:

- `glyph_width`, `glyph_height`, `glyph_count`: visible bitmap dimensions
  and number of glyphs.
- `bytes_per_glyph`: byte stride between consecutive glyphs.
- `row_stride`: byte distance between consecutive rows within one glyph.
- `row_offset`: byte offset of the first row in a glyph.
- `leftmost_bit`: bit number (0..7) representing the leftmost pixel.
- `bit_step`: normally -1 for MSB-to-LSB left-to-right, +1 for the reverse.
- `advance_width`: BDF horizontal advance. May differ from bitmap width.
- `font_ascent`, `font_descent`: BDF vertical metrics.

For pixel x in row y, the source bit is
`leftmost_bit + x * bit_step`; bit 7 is the most significant bit.
The byte is at `glyph_index * bytes_per_glyph + row_offset + y * row_stride`.
Profiles for multi-byte rows can be added without changing the model by
extending the row-byte addressing rules; the current implementation expects
each row to fit in one byte.

A mapping file is independent JSON:

```json
{
  "mapping": {
    "32": "U+0020",
    "33": "U+0021",
    "65": "U+0041",
    "193": "U+0410"
  }
}
```

Keys are decimal device character codes (glyph indices). Values are Unicode
scalars written as `U+XXXX` or integer code points. Only mapped glyphs are
emitted by default. Use `--include-unmapped-pua` to additionally emit
unmapped glyphs in the Private Use Area U+E000..U+F8FF. PUA assignments are
debugging placeholders, not claims about the device's encoding.

The BDF generator preserves one bitmap pixel per source pixel. BDF's
`BBX` y-offset is zero and the bitmap rows are emitted top-to-bottom. Font
engines may position glyphs according to their own baseline conventions;
inspect the result in multiple renderers before declaring visual equivalence.
