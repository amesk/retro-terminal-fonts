# Device profiles

Each device directory should contain:

- `device.json`: byte layout and glyph geometry;
- `mapping.json`: device character code to Unicode mapping;
- `README.md`: hardware identification, source provenance, references,
  uncertainties, and licensing notes;
- optionally, redistributable source bytes and generated review artifacts.

Do not create a profile by copying dimensions from an unverified secondary
description. Record uncertainty and leave the device out of automated builds
until its byte layout is established.
