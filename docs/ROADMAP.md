# Roadmap

## 0.1 — reproducible bitmap pipeline

- [x] Define device-profile and code-mapping separation.
- [x] Inspect ROM length and calculate SHA-256 / CRC32.
- [x] Generate BDF from byte-oriented glyph data.
- [x] Validate generated BDF bitmaps against source bytes.
- [x] Add synthetic unit tests and CI.
- [ ] Run CI on GitHub and fix any platform-specific issues.

## 0.2 — first documented device

- [ ] Select one device with a source dump whose provenance and redistribution
      terms can be documented.
- [ ] Verify dump length and checksums against independent references.
- [ ] Review glyph orientation and visible geometry against documentation or
      photographs of real hardware.
- [ ] Publish a complete device profile and Unicode mapping with citations.
- [ ] Publish the first BDF and validation report.

## 0.3 — font packaging

- [ ] Validate FontForge BDF import and TTF metrics.
- [ ] Produce WOFF2 and browser specimen pages.
- [ ] Add deterministic build metadata and artifact checksums.
- [ ] Document font naming, versioning, and per-device licensing.

## Later

- [ ] Support multi-byte row layouts and unusual ROM interleaving.
- [ ] Add PNG/SVG glyph atlases and HTML specimen generator.
- [ ] Add per-device display geometry profiles (cell pitch, scanline
      replication, cursor and special graphics metadata).
- [ ] Add reproducible ROM extraction adapters where legally and technically
      appropriate.
- [ ] Add additional DEC and Soviet terminal families.
