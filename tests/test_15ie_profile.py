import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEVICE = ROOT / "devices/elektronika-15ie-00-013"


class FifteenIEProfileTests(unittest.TestCase):
    def test_source_dump_matches_published_checksums(self):
        profile = json.loads((DEVICE / "device.json").read_text(encoding="utf-8"))
        rom = bytes.fromhex((DEVICE / "source/chargen-15ie.hex").read_text(encoding="ascii"))
        import hashlib
        import zlib
        self.assertEqual(len(rom), 2048)
        self.assertEqual(hashlib.sha1(rom).hexdigest(), profile["source"]["sha1"])
        self.assertEqual(f"{zlib.crc32(rom) & 0xffffffff:08x}", profile["source"]["crc32"])

    def test_koi7_n1_letters_are_complete_and_unique(self):
        mapping = json.loads((DEVICE / "mapping.json").read_text(encoding="utf-8"))["mapping"]
        cyrillic = {int(code): int(value[2:], 16) for code, value in mapping.items() if int(code) >= 192}
        self.assertEqual(len(cyrillic), 63)
        self.assertEqual(len(set(cyrillic.values())), 63)
        self.assertEqual(cyrillic[192], 0x044E)  # ю
        self.assertEqual(cyrillic[224], 0x042E)  # Ю
        self.assertEqual(cyrillic[254], 0x0427)  # Ч


if __name__ == "__main__":
    unittest.main()
