# Contributing

Useful contributions include source research, dump verification, device
profiles, Unicode mapping review, screenshots from physical devices, and tests.

## Adding a device

1. Open a discussion or issue identifying the device and the exact source.
2. Add a profile under `devices/<device-id>/device.json`.
3. Add a separate `mapping.json`; cite the source of the mapping in metadata
   or accompanying documentation.
4. Do not commit ROM bytes until redistribution rights are clear.
5. Run inspection, generation, and validation commands.
6. Include a small synthetic fixture or a legally redistributable test sample.
7. Document known uncertainties rather than silently guessing.

## Code

- Python 3.10+, standard library only for core tooling.
- Keep byte-layout logic independent of device-specific knowledge.
- Add tests for malformed profiles, truncated ROMs, duplicate Unicode
  assignments, and bitmap round-trips.
- Never alter source bytes in-place.
