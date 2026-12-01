# Elektronika 15IE-00-013

## Character generator

The source contains 256 glyphs, each 7x8 pixels, stored as eight bytes per
glyph. Bits 7..1 of each byte encode the seven visible pixels; bit 0 is unused.
The source comment in the upstream emulator identifies the original dump as
2048 bytes with CRC32 `ed16bf6b` and SHA-1
`6af9fb75f5375943d5c0ce9ed408e0fb4621b17e`.

The two banks are described by the upstream source as Latin (indices
`0x00-0x7F`) and Cyrillic (`0x80-0xFF`). The N1 profile maps the Cyrillic
bank using the KOI-7 N1 reference table in GOST 27463-87. The separate N2
profile uses the Latin/N0-compatible bank at codes `0x20-0x5F` and the
uppercase Cyrillic glyphs at codes `0x60-0x7E`, corresponding to the
historical KOI-7 N2 arrangement: Latin uppercase remains available while
lowercase Latin positions are reassigned to uppercase Cyrillic. Ё/ё and
uppercase Ъ are not represented.

## Profiles

- `mapping.json` / `Elektronika-15IE-00-013.woff2`: KOI-7 N1 Cyrillic
  mapping (32 lowercase and 31 uppercase letters in the Cyrillic bank).
- `mapping-koi7-h2.json` / `Elektronika-15IE-00-013-KOI7-H2.woff2`:
  KOI-7 N2 mapping (Latin uppercase plus uppercase Cyrillic only).

The N2 table is a historical profile, not part of the current GOST 27463-87
tables. The mapping is derived from the historical KOI-7 N2 table; terminal
specific punctuation variants should be verified against original documentation
or hardware before being treated as universal.

## References

- Historical KOI-7 N2 table and description:
  https://ru.wikipedia.org/wiki/КОИ-7
- GOST 27463-87, KOI-7 N0/N1:
  https://files.stroyinf.ru/Data2/1/4294827/4294827230.pdf
- 15IE technical description, section 6.1.3:
  https://emuverse.ru/wiki/15ИЭ-00-013/Техническое_описание
- Upstream character-generator data:
  https://github.com/mitrenga/tetris/blob/master/app/ie15Chargen.js

## Caveat

The technical description confirms a 7x8 character matrix and 8-bit memory
data, but does not in the cited section explicitly state that external terminal
character codes are exactly these two-bank mappings. The ROM annotation
provides the Latin/Cyrillic bank split. Treat the N1 and N2 profiles as explicit
Unicode views over the same ROM, and verify device-specific punctuation and
control behavior against real terminal output where possible.
