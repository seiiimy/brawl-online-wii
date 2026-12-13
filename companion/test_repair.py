import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import guided
import releases


class Repair(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "sd"
        self.root.mkdir()
        self.zip = Path(tmp.name) / "base.zip"
        with zipfile.ZipFile(self.zip, "w") as z:
            z.writestr("release/Project+/pf/menu.pac", b"menu")
            z.writestr("release/apps/project+/boot.dol", b"launcher")
            z.writestr("release/private/disc", b"skip")
        data = self.zip.read_bytes()
        self.enterContext(patch.dict(releases.PACKS, Lite=("base.zip",len(data),hashlib.sha256(data).hexdigest())))
        self.enterContext(patch("guided.validate_target"))
        self.enterContext(patch("card.verify_volume"))
        self.backup = self.enterContext(patch("guided.snapshots.protect"))
        self.download = self.enterContext(patch("guided.download",return_value=self.zip))

    def repair(self):
        return guided.repair_base(self.root,None,True,"Lite",self.zip.parent,lambda *a: None)

    def test_missing_and_retry(self):
        custom = self.root / "custom"
        custom.write_bytes(b"mine")
        self.assertEqual(self.repair(),2)
        self.assertEqual(self.repair(),0)
        self.assertEqual(custom.read_bytes(),b"mine")
        self.assertFalse((self.root / "private").exists())
        self.assertEqual((self.root / "Project+/pf/menu.pac").read_bytes(),b"menu")

    def test_changed_file_stops_before_any_write(self):
        boot = self.root / "apps/project+/boot.dol"
        boot.parent.mkdir(parents=True)
        boot.write_bytes(b"mine")
        with self.assertRaises(ValueError):
            self.repair()
        self.assertEqual(boot.read_bytes(),b"mine")
        self.assertFalse((self.root / "Project+").exists())

    def test_failed_backup(self):
        self.backup.side_effect = OSError
        with self.assertRaises(OSError):
            self.repair()
        self.download.assert_not_called()

    def test_bad_archive(self):
        self.zip.write_bytes(b"bad")
        with self.assertRaises(ValueError):
            self.repair()
        self.assertEqual(list(self.root.iterdir()),[])

    def test_changed_volume(self):
        guided.validate_target.side_effect = [None,None,ValueError("changed")]
        with self.assertRaises(ValueError):
            self.repair()
        self.assertEqual(list(self.root.iterdir()),[])

    def test_incomplete_recheck(self):
        with patch("guided.prepare",side_effect=[1,1]):
            with self.assertRaisesRegex(ValueError,"still missing"):
                self.repair()
