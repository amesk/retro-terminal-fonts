# Retro Terminal Fonts

**Recovering the character generators of historic computer terminals.**

Retro Terminal Fonts is an open-source research and tooling project for preserving
the bitmap character generators used by historic terminals and computer systems.
It aims to turn documented, legally redistributable ROM dumps and reconstructed
glyph matrices into reproducible modern artifacts:

- source ROM dumps (where redistribution is permitted);
- normalized glyph bitmaps and character-code mappings;
- BDF bitmap fonts;
- TTF/OTF and WOFF2 web fonts;
- validation reports and provenance metadata.

The project is about **hardware character-generator preservation**, not merely
collecting fonts that look retro.

## Goals

1. Preserve the original bytes and record their provenance and checksums.
2. Describe each device's glyph geometry and bit layout explicitly.
3. Keep device character codes separate from Unicode mappings.
4. Generate deterministic bitmap-font artifacts from normalized source data.
5. Validate every generated glyph against the source bitmap.
6. Make the resulting fonts useful to emulators, browser applications,
   documentation, games, and digital-heritage projects.

## Initial targets

The first research targets are:

| Device | Family | Notes |
| --- | --- | --- |
| DEC VT52 | Digital Equipment Corporation | Original character-generator data and display geometry to be verified |
| DEC VT100 | Digital Equipment Corporation | ROM glyphs plus VT100-specific display behavior |
| Elektronika 15IE-00-013 | Soviet terminal | Cyrillic character generator; source dump and code mapping require provenance review |

These are research targets, not a claim that every source ROM is already included
or cleared for redistribution.

## Repository layout

```text
devices/
  <device-id>/
    device.json       # geometry, bit order, code range, provenance
    mapping.json      # device code -> Unicode (kept separate from ROM)
    source/           # only sources whose licenses permit redistribution
    glyphs/           # optional normalized, reviewable glyph data
tools/
  retrofonts.py       # inspect ROM, generate BDF, validate glyphs
  fontforge.py        # optional FontForge conversion helper
tests/
  fixtures/           # synthetic test ROMs; no third-party ROM data
  test_retrofonts.py
docs/
  FORMAT.md
  SOURCES.md
  CONTRIBUTING.md
```

Generated fonts and reports belong in release artifacts or a clearly documented
build directory. Do not commit generated binaries until their source data and
redistribution terms are understood.

## Quick start

Requires Python 3.10 or later. The core ROM inspection, BDF generation, and
validation tools use only the Python standard library.

```bash
python tools/retrofonts.py inspect path/to/character-generator.bin \
  --glyph-width 7 --glyph-height 8 --glyph-count 256

python tools/retrofonts.py bdf path/to/character-generator.bin \
  --device devices/example/device.json \
  --mapping devices/example/mapping.json \
  --output build/example.bdf

python tools/retrofonts.py validate path/to/character-generator.bin \
  --device devices/example/device.json \
  --mapping devices/example/mapping.json \
  --bdf build/example.bdf
```

See [docs/FORMAT.md](docs/FORMAT.md) for the device and mapping formats.

## Important: ROMs, fonts, and licensing

A ROM dump may be historically significant without being legally redistributable.
The copyright status of firmware, extracted glyph data, and derivative font files
must be assessed separately for each device and jurisdiction.

For every source, record at least:

- the physical device and ROM part number, if known;
- dump/archive URL and access date;
- dump author and acquisition method, if known;
- checksum of the exact source bytes;
- any published checksum used for cross-validation;
- license or rights statement, with a link;
- whether redistribution of the dump and derived artifacts is permitted.

Do not add a ROM dump, extracted glyph table, or generated font to this repository
unless its redistribution status is documented. Tools and original project code
can be MIT-licensed independently of third-party firmware data.

## Design principles

- **Source bytes are immutable.** Never silently repair, reorder, or normalize a ROM.
- **No guessed Unicode.** Device codes and Unicode are separate layers. Unknown
  mappings remain explicitly unmapped.
- **Geometry is data.** Width, height, row stride, bit order, active bits, and
  glyph offsets are per-device metadata, not hard-coded assumptions.
- **BDF is an interchange format, not the source of truth.** Preserve source
  bitmaps and mappings so other renderers can be generated later.
- **Hardware fidelity and browser convenience are different goals.** A WOFF2
  font is useful, but it cannot reproduce CRT scan behavior, pixel replication,
  phosphor, cursor circuitry, or terminal protocol semantics.

## Status

Early development. The repository currently defines the project scope and
architecture. Device profiles, reproducible extraction, and the first verified
font are the initial milestones.

## Contributing

See [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md). Contributions that improve
source provenance, verify glyphs against physical documentation, or add tests
are especially welcome.
