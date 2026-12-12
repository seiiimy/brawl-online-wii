import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import guided as g

class Guided(unittest.TestCase):
    def test_paths(self):
        with tempfile.TemporaryDirectory() as t, patch.object(g,"verify_volume"), patch.object(g,"Path",wraps=Path) as path:
            root=Path(t)
            path.return_value=root
            volume=SimpleNamespace(filesystem="FAT32")
            config=root/"Project+/launcher/config.xml"
            config.parent.mkdir(parents=True)
            for mode in ("disc","usb","auto"):
                config.write_text(f"<root><launcher><config><global><loadMethod>{mode}</loadMethod></global></config></launcher></root>")
                for usb in (True,False):
                    if mode in ("auto","usb" if usb else "disc"):
                        g.validate_target(root,volume,usb)
                    else:
                        with self.assertRaises(ValueError): g.validate_target(root,volume,usb)
            (root/"wbfs").mkdir()
            with self.assertRaises(ValueError): g.validate_target(root,volume,True)

    def test_backup_first(self):
        with patch.object(g,"validate_target"),patch.object(g.snapshots,"protect",side_effect=OSError), \
             patch.object(g,"prepare") as install,patch.object(g.check,"install") as pair,patch.object(g,"download") as download:
            with self.assertRaises(OSError):
                g.setup(None,None,True,"Lite",False,None,None,lambda *a:None)
            for call in (install,pair,download): call.assert_not_called()

    def test_custom_card(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp, patch.object(g,"CORE",{"a":hashlib.sha256(b"ok").hexdigest()}):
            p=Path(tmp)
            (p/"Project+/launcher").mkdir(parents=True)
            (p/"Project+/launcher/config.xml").write_bytes(b"custom")
            (p/"Project+/pf/plugins").mkdir(parents=True)
            self.assertFalse(g.installed(p))
            (p/"a").write_bytes(b"ok")
            self.assertTrue(g.installed(p))
            (p/"a").write_bytes(b"other")
            with self.assertRaises(ValueError): g.installed(p)
            self.assertEqual((p/"a").read_bytes(),b"other")

    def test_steps(self):
        self.assertIn("reopen",g.next_step(b"BWU1",2,3))
        self.assertIn("Wii Check 3",g.next_step(b"BWL1",3,3))
        self.assertIn("Wait",g.next_step(b"BWG1",0,2))
        self.assertIn("reported game 2",g.next_step(b"BWG1",2,2))
        self.assertIn("No game",g.next_step(b"BWG1",0,0))
