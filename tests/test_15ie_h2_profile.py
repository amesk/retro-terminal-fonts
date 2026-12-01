import json
import unittest
from pathlib import Path

from tools import build_15ie_h2_font as h2


class KOI7H2MappingTests(unittest.TestCase):
    def test_mapping_covers_printable_7_bit_codes(self):
        mapping = h2.load_mapping()
        self.assertEqual(set(mapping), set(range(0x20, 0x7F)))

    def test_latin_uppercase_is_preserved(self):
        mapping = h2.load_mapping()
        self.assertEqual(mapping[0x41], ord("A"))
        self.assertEqual(mapping[0x5A], ord("Z"))

    def test_lowercase_latin_positions_are_uppercase_cyrillic(self):
        mapping = h2.load_mapping()
        self.assertEqual(mapping[0x61], ord("А"))
        self.assertEqual(mapping[0x62], ord("Б"))
        self.assertEqual(mapping[0x65], ord("Е"))
        self.assertEqual(mapping[0x79], ord("Ы"))
        self.assertEqual(mapping[0x7E], ord("Ч"))

    def test_no_cyrillic_lowercase_or_yo(self):
        mapping = h2.load_mapping()
        self.assertFalse(any(0x0430 <= cp <= 0x044F for cp in mapping.values()))
        self.assertNotIn(0x0401, mapping.values())
        self.assertNotIn(0x0451, mapping.values())


if __name__ == "__main__":
    unittest.main()
