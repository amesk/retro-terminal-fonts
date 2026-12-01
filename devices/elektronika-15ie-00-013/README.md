# Elektronika 15IE-00-013

## Character generator

The source contains 256 glyphs, each 7x8 pixels, stored as eight bytes per
glyph. Bits 7..1 of each byte encode the seven visible pixels; bit 0 is unused.
The source comment in the upstream emulator identifies the original dump as
2048 bytes with CRC32 `ed16bf6b` and SHA-1
`6af9fb75f5375943d5c0ce9ed408e0fb4621b17e`.

The two banks are described by the upstream source as Latin (octal 000-177)
and Cyrillic (octal 200-377). The mapping in `mapping.json` treats the first
bank as KOI-7 N0-compatible Latin and the second as KOI-7 N1 Cyrillic,
selected by the high bit.

The Cyrillic mapping follows the reference KOI-7 N1 table in GOST 27463-87,
figure 4, page 7. The standard's table places 32 lower-case and 32 upper-case
Russian letters in columns 4-7. The 15IE font ROM's final glyph is the solid
block, represented here as U+2588. Ё/ё is not present in the KOI-7 N1 alphabet
and is not synthesized.

References:
- GOST 27463-87, KOI-7 N1 table: https://files.stroyinf.ru/Data2/1/4294827/4294827230.pdf#page=8
- 15IE technical description, section 6.1.3: https://emuverse.ru/wiki/15ИЭ-00-013/Техническое_описание
- Upstream character-generator data: https://github.com/mitrenga/tetris/blob/master/app/ie15Chargen.js

## Important caveat

The technical description confirms a 7x8 character matrix and 8-bit memory
data, but does not in the cited section explicitly state that the external
terminal character codes are exactly the two-bank mapping used here. The
upstream ROM annotation provides the Latin/Cyrillic bank split. This font
therefore exposes the documented KOI-7 N1 Cyrillic set in Unicode; it should
be checked against real terminal output before treating every control and
punctuation position as a byte-for-byte encoding specification.
