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

    def test_skip_backup_on_existing_card(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(g,"validate_target") as validate, \
             patch.object(g.snapshots,"protect") as protect,patch.object(g,"installed",return_value=True), \
             patch.object(g,"download") as download,patch.object(g,"verify_volume") as verify, \
             patch.object(g.check,"install",return_value=Path(tmp)) as pair:
            root=Path(tmp)
            (root/"theme.bin").touch()
            g.setup(root,None,True,"Lite",False,SimpleNamespace(key=b"k"),"ip",lambda *a:None,backup=False)
            protect.assert_not_called()
            download.assert_not_called()
            self.assertEqual(validate.call_count,2)
            pair.assert_called_once_with(root,None,"ip",b"k",False)
            verify.assert_called_once_with(root,None)

    def test_skip_still_rejects_wrong_card(self):
        with patch.object(g,"validate_target",side_effect=ValueError), \
             patch.object(g.check,"install") as pair,patch.object(g,"download") as download:
            with self.assertRaises(ValueError):
                g.setup(None,None,True,"Lite",False,None,None,lambda *a:None,backup=False)
            pair.assert_not_called()
            download.assert_not_called()

    def test_cancel_without_backup(self):
        guide=g.Guide.__new__(g.Guide)
        guide.busy=False
        guide.server=None
        guide.backup=guide.logs=SimpleNamespace(get=lambda:False)
        guide.edition=SimpleNamespace(get=lambda:"Full")
        with patch.object(g.messagebox,"askokcancel",return_value=False) as ask, \
             patch.object(g.threading,"Thread") as thread:
            for repair in (False,True):
                guide.connect(SimpleNamespace(root="E:/"),repair)
                self.assertIn("E:/",ask.call_args.args[1])
                self.assertIn("No backup",ask.call_args.args[1])
                self.assertEqual(ask.call_args.kwargs["default"],"cancel")
            thread.assert_not_called()

    def test_new_card_without_backup(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(g,"validate_target"), \
             patch.object(g.snapshots,"protect") as protect,patch.object(g,"installed",side_effect=[False,True]), \
             patch.object(g,"download",return_value="archive"),patch.object(g,"prepare") as prepare, \
             patch.object(g,"verify_volume"),patch.object(g.check,"install",return_value=Path(tmp)) as pair:
            root=Path(tmp)
            (root/"theme.bin").touch()
            progress=lambda *args:None
            g.setup(root,"volume",False,"Full",False,SimpleNamespace(key=b"k"),"ip",progress,backup=False)
            protect.assert_not_called()
            prepare.assert_called_once_with(root,"archive","Full",False,True,progress,"volume")
            pair.assert_called_once()

    def test_repair_backup_failure_stops_download(self):
        with patch.object(g,"validate_target"),patch.object(g.snapshots,"protect",side_effect=OSError), \
             patch.object(g,"download") as download:
            with self.assertRaises(OSError):
                g.repair_base(None,None,True,"Lite",None,lambda *a:None)
            download.assert_not_called()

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
