import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from brawl_source import scan, check_sd, describe


class SourceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.header = b"RSBE01" + bytes(18) + b"\x5d\x1c\x9e\xa3" + bytes(4)

    def test_empty(self):
        check_sd(self.root)
        self.assertIn("No image", describe(scan(self.root)))

    def test_renamed_iso_read_only(self):
        image = self.root / "Anything.ISO"
        image.write_bytes(self.header)
        self.assertEqual(scan(self.root), {"US"})
        with self.assertRaisesRegex(ValueError, "separate FAT32"):
            check_sd(self.root)
        self.assertEqual(image.read_bytes(), self.header)
        self.assertEqual(list(self.root.iterdir()), [image])

    def test_nested_wbfs(self):
        folder = self.root / "wbfs" / "Brawl"
        folder.mkdir(parents=True)
        with (folder / "game.WBFS").open("wb") as f:
            f.write(b"WBFS" + bytes(4) + bytes([9, 21, 0, 0, 1]))
            f.seek(1 << 21)
            f.write(self.header)
        self.assertEqual(scan(self.root), {"US"})

    def test_wrong_region_and_fake_filename(self):
        (self.root / "RSBE01.iso").write_bytes(b"RSBE01")
        (self.root / "pal.iso").write_bytes(self.header.replace(b"RSBE", b"RSBP"))
        self.assertEqual(scan(self.root), {"region", "unknown"})

    def test_bad_shift(self):
        (self.root / "bad.wbfs").write_bytes(b"WBFS" + bytes(4) + bytes([9,255,0,0,1]) + bytes(20))
        self.assertEqual(scan(self.root), {"unknown"})

    def test_scan_limit(self):
        (self.root / "item").touch()
        self.assertEqual(scan(self.root, budget=0), {"partial"})

    def test_unreadable(self):
        with patch("brawl_source.os.scandir", side_effect=PermissionError):
            with self.assertRaisesRegex(ValueError, "incomplete"):
                check_sd(self.root)

    def test_ignores_unrelated_folders(self):
        (self.root / "Project+").mkdir()
        (self.root / "Project+" / "custom.iso").write_bytes(self.header)
        self.assertEqual(scan(self.root), set())

    def test_orphan_split_protects_drive(self):
        (self.root/"Brawl.wbf1").write_bytes(b"x")
        with self.assertRaisesRegex(ValueError,"WBFS part missing"):
            check_sd(self.root)

    def test_split_order_and_gap(self):
        with (self.root/"Game.wbfs").open("wb") as f:
            f.write(b"WBFS"+bytes(4)+bytes([9,15,0,0,1]))
            f.seek(32768)
            f.write(self.header)
        (self.root/"game.WBF2").write_bytes(b"b")
        self.assertEqual(scan(self.root),{"US","gap"})
        (self.root/"Game.wbf1").write_bytes(b"a")
        self.assertEqual(scan(self.root),{"US","split"})

    def test_same_stem_in_another_directory_is_not_a_match(self):
        (self.root/"games").mkdir()
        (self.root/"games"/"title.wbf1").write_bytes(b"a")
        (self.root/"title.wbfs").write_bytes(b"bad")
        self.assertIn("gap",scan(self.root))
