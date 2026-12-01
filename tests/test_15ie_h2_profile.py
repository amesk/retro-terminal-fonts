import json
import unittest
from pathlib import Path


MAPPING_PATH = (
    Path(__file__).resolve().parents[1]
    / "devices/elektronika-15ie-00-013/mapping-koi7-h2.json"
)


class KOI7H2MappingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads(MAPPING_PATH.read_text(encoding="utf-8"))["mapping"]
        cls.mapping = {int(code): int(value[2:], 16) for code, value in data.items()}

    def test_mapping_covers_printable_7_bit_codes(self):
        self.assertEqual(set(self.mapping), set(range(0x20, 0x7F)))

    def test_latin_uppercase_is_preserved(self):
        self.assertEqual(self.mapping[0x41], ord("A"))
        self.assertEqual(self.mapping[0x5A], ord("Z"))

    def test_lowercase_latin_positions_are_uppercase_cyrillic(self):
        self.assertEqual(self.mapping[0x61], ord("А"))
        self.assertEqual(self.mapping[0x62], ord("Б"))
        self.assertEqual(self.mapping[0x65], ord("Е"))
        self.assertEqual(self.mapping[0x79], ord("Ы"))
        self.assertEqual(self.mapping[0x7E], ord("Ч"))

    def test_no_cyrillic_lowercase_or_yo(self):
        self.assertFalse(any(0x0430 <= cp <= 0x044F for cp in self.mapping.values()))
        self.assertNotIn(0x0401, self.mapping.values())
        self.assertNotIn(0x0451, self.mapping.values())


if __name__ == "__main__":
    unittest.main()
