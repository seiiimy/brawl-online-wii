import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import wii_account as link


class TestBuildKey(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.loader=self.root/"apps/brawl-wii-check/loader.dol"
        self.loader.parent.mkdir(parents=True)
        self.loader.touch()
        self.gct=self.root/"Project+/RSBE01.GCT"
        self.gct.parent.mkdir()
        self.gct.touch()
        self.digests={self.loader: link.USB_LOADER, self.gct: sorted(link.USB_CODES)[0]}
        mock=patch.object(link.snapshots,"digest",side_effect=self.digests.__getitem__)
        mock.start()
        self.addCleanup(mock.stop)

    def test_usb_no_launcher(self):
        for code in link.USB_CODES:
            self.digests[self.gct]=code
            raw=f"boot={link.USB_LOADER}\nNETPLAY.GCT=-\nNETBOOST.GCT=-\nRSBE01.GCT={code}\nBOOST.GCT=-\n"
            self.assertEqual(link.build_key(self.root),"Project+:"+hashlib.sha256(raw.encode()).hexdigest()[:32])

    def test_integrated_sd_and_legacy(self):
        self.digests[self.loader]=link.SD_LOADER
        self.digests[self.gct]=link.SD_CODE
        integrated=link.build_key(self.root)
        boot=self.root/"apps/project+/boot.dol"
        boot.parent.mkdir()
        boot.touch()
        self.digests[boot]="ccf42b99dc2d25b7b18886c3843441c4a8fed227244cc0e2860ccdd0874d4e08"
        self.assertEqual(integrated,link.build_key(self.root))
        self.loader.unlink()
        self.assertNotEqual(integrated,link.build_key(self.root))

    def test_mixed_or_unknown(self):
        for loader,code in [(link.USB_LOADER,link.SD_CODE),(link.SD_LOADER,next(iter(link.USB_CODES))),
                            (link.USB_LOADER,"a"*64),("b"*64,link.SD_CODE)]:
            self.digests.update({self.loader:loader,self.gct:code})
            with self.assertRaises(link.AccountError):
                link.build_key(self.root)

    def test_pc_card(self):
        pc=self.gct.parent/"NETPLAY.GCT"
        pc.touch()
        self.digests[pc]="c"*64
        with self.assertRaises(link.AccountError):
            link.build_key(self.root)


if __name__=="__main__":
    unittest.main()
