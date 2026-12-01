# Source data and provenance

No third-party ROM dumps are bundled in this repository at this stage.

Before adding a device source, create a provenance record and verify:

1. Exact device model and board/ROM part number.
2. Dump origin and URL, acquisition date, and dump author if known.
3. Exact byte length and SHA-256 (plus any historically published checksums).
4. Whether the dump is raw, interleaved, inverted, nibble-swapped, or otherwise
   transformed. Preserve the untouched original separately.
5. The rights status of the ROM and of extracted/derived glyph data.
6. Independent validation against a second dump, schematic, service manual,
   emulator implementation, or physical hardware.

A checksum match proves byte identity with a reference, not authenticity or
permission to redistribute.

## Candidate research leads

These are leads to investigate, not blanket permission to copy data:

- DEC VT52: the fritzm/vt52 project and relevant DEC documentation.
- DEC VT100: PCjs VT100 ROM documentation and MAME's VT100 implementation.
- Elektronika 15IE-00-013: the mitrenga/tetris project and MAME's IE15 device.

For each lead, inspect the source repository's license and the specific ROM
file's provenance and rights statement. A repository-level license may not
cover firmware blobs or data imported from elsewhere.
