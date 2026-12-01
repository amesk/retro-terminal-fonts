import json
import tempfile
import unittest
from pathlib import Path

from tools.retrofonts import bdf_text, glyph_bitmap, load_mapping, load_profile, parse_bdf_bitmaps


class RetroFontsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.profile_path = self.root / "device.json"
        self.profile_path.write_text(json.dumps({
            "id": "synthetic",
            "name": "Synthetic test font",
            "glyph_width": 8,
            "glyph_height": 2,
            "glyph_count": 2,
            "bytes_per_glyph": 2,
            "row_stride": 1,
            "leftmost_bit": 7,
            "bit_step": -1
        }))
        self.profile = load_profile(self.profile_path)
        self.rom = bytes([0b10000001, 0b01000010, 0b11110000, 0b00001111])

    def tearDown(self):
        self.tmp.cleanup()

    def test_extracts_bits_msb_first(self):
        self.assertEqual(glyph_bitmap(self.rom, self.profile, 0),
                         [[1,0,0,0,0,0,0,1], [0,1,0,0,0,0,1,0]])

    def test_bdf_round_trip(self):
        mapping = {0: 0x41, 1: 0x42}
        text = bdf_text(self.rom, self.profile, mapping)
        path = self.root / "font.bdf"
        path.write_text(text, encoding="ascii")
        parsed = parse_bdf_bitmaps(path)
        self.assertEqual(parsed[0x41], ["81", "42"])
        self.assertEqual(parsed[0x42], ["F0", "0F"])

    def test_duplicate_unicode_rejected(self):
        mapping_path = self.root / "mapping.json"
        mapping_path.write_text(json.dumps({"mapping": {"0": "U+0041", "1": "U+0041"}}))
        with self.assertRaises(ValueError):
            load_mapping(mapping_path, self.profile)

    def test_invalid_unicode_rejected(self):
        mapping_path = self.root / "mapping.json"
        mapping_path.write_text(json.dumps({"mapping": {"0": "U+D800"}}))
        with self.assertRaises(ValueError):
            load_mapping(mapping_path, self.profile)


if __name__ == "__main__":
    unittest.main()
