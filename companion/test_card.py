import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile
from unittest.mock import patch
import card

class Setup(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        folder=Path(self.tmp.name)
        self.root=folder/"card"
        self.root.mkdir()
        self.archive=folder/"release.zip"
        with zipfile.ZipFile(self.archive,"w") as z:
            for file in ["apps/project+/boot.dol","Project+/RSBE01.GCT","private/wii/test"]:
                z.writestr("release/"+file,b"fixture")
        data=self.archive.read_bytes()
        p=patch.dict(card.PACKS,{"Test":("",len(data),hashlib.sha256(data).hexdigest())})
        p.start()
        self.addCleanup(p.stop)
    def install(self,write=True,hackless=False):
        return card.prepare(self.root,self.archive,"Test",hackless,write)
    def test_resume(self):
        self.assertEqual(self.install(False),2)
        self.assertFalse(list(self.root.iterdir()))
        self.assertEqual(self.install(),2)
        self.assertFalse((self.root/"private").exists())
        self.assertEqual(self.install(),0)
        self.assertEqual(self.install(hackless=True),1)
    def test_conflicts(self):
        (self.root/"Project+").mkdir()
        for name in ["NETPLAY.GCT","RSBE01.GCT"]:
            existing=self.root/"Project+"/name
            existing.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                self.install()
            self.assertFalse((self.root/"apps").exists())
            self.assertEqual(existing.read_bytes(),b"changed")
            existing.unlink()
    def test_wrong_archive(self):
        self.archive.write_bytes(b"truncated")
        with self.assertRaises(ValueError):
            self.install()
        self.assertFalse(list(self.root.iterdir()))
    def test_disk_full(self):
        with patch("card.shutil.disk_usage") as usage:
            usage.return_value.free=0
            with self.assertRaises(ValueError):
                self.install()
        self.assertFalse(list(self.root.iterdir()))

if __name__=="__main__":
    unittest.main()
