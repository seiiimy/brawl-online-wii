import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import hero_check as hc


class Candidate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.c = b"BWC1" + (8).to_bytes(4, "big") + b"s"*64 + b"d"*300
        self.g = b"BWG1" + (3).to_bytes(4, "big") + b"g"*364
        (self.d/"dist").mkdir()
        notes = []
        for name, data in [("game.bwg",self.g),("checker.bwc",self.c),
                           ("NOTICES.txt",b"notices"),("dist/BrawlWiiSetupCheck.exe",b"installer")]:
            (self.d/name).write_bytes(data)
            notes.append(hashlib.sha256(data).hexdigest())
        (self.d/"notes.md").write_text("\n".join(notes))
        (self.d/"boot.sig").write_bytes(self.c[8:72])
        (self.d/"boot.dol").write_bytes(self.c[72:])
        pin = self.d/"stub.py"
        pin.write_text('"'+hashlib.sha256(self.c[8:]).hexdigest()+'"')
        self.enterContext(patch.multiple(hc.check, VERSION=8, META=b"<app><version>8</version></app>",
                                         ASSETS=self.d, __file__=str(pin)))
        self.verify = self.enterContext(patch.object(hc.updates,"verify",side_effect=lambda data,kind:int.from_bytes(data[4:8],"big")))
        self.current = self.enterContext(patch.object(hc.channel,"current"))

    def test_offline(self):
        self.assertEqual(hc.check_candidate(self.d),(3,8))
        self.current.assert_not_called()
        self.assertEqual(self.verify.call_count,2)

    def test_no_reuse(self):
        self.current.return_value = self.c
        with self.assertRaisesRegex(ValueError,"newer"):
            hc.check_candidate(self.d,True)

    def test_game_drift(self):
        self.current.side_effect = [b"BWC1"+(7).to_bytes(4,"big"),b"different"]
        with self.assertRaisesRegex(ValueError,"game change"):
            hc.check_candidate(self.d,True)

    def test_asset_drift(self):
        (self.d/"boot.dol").write_bytes(b"wrong")
        with self.assertRaisesRegex(ValueError,"build inputs"):
            hc.check_candidate(self.d)

    def test_installer_changed(self):
        (self.d/"dist/BrawlWiiSetupCheck.exe").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"digest"):
            hc.check_candidate(self.d)

    def test_reject_unsigned(self):
        self.verify.side_effect=ValueError("signature")
        with self.assertRaisesRegex(ValueError,"signature"):
            hc.check_candidate(self.d)
        self.current.assert_not_called()
