from pathlib import Path
import unittest, tempfile, hashlib
from unittest.mock import patch
import snapshots as s

class Backups(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pc,self.sd,self.usb,self.new=[Path(tmp.name)/n for n in ("pc","sd","usb","new")]
        for p in (self.sd,self.usb,self.new):
            p.mkdir()
        (self.sd/"stages").mkdir()
        (self.sd/"empty").mkdir()
        (self.sd/"stages"/"custom.bin").write_bytes(b"custom")
        (self.usb/"game.wbfs").write_bytes(b"x"*1048580)
        self.progress=lambda *a:None
        self.targets=[(self.sd,None),(self.usb,None)]

    def backup(self):
        return s.protect(self.targets,self.progress,self.pc)

    def restore(self,m):
        return s.restore(m,self.new,None,self.progress,self.pc)

    def test_both_and_versions(self):
        a,b=self.backup()
        self.backup()
        self.assertEqual(len(list((self.pc/"files").iterdir())),2)
        (self.sd/"stages"/"custom.bin").write_bytes(b"changed")
        newer,_=self.backup()
        self.restore(a)
        self.restore(a)
        self.assertTrue((self.new/"empty").is_dir())
        with self.assertRaises(ValueError):
            self.restore(newer)
        self.assertEqual((self.new/"stages"/"custom.bin").read_bytes(),b"custom")
        self.restore(b)
        self.assertEqual((self.new/"game.wbfs").stat().st_size,1048580)

    def test_concurrent_small_files(self):
        for i in range(75):
            (self.sd/str(i)).write_bytes(bytes([i%3])*32)
        events=[]
        m=s.snapshot(self.sd,None,lambda *a:events.append(a),self.pc)
        self.assertEqual(events[-1][1:],(78,78))
        self.assertEqual(len(list((self.pc/"files").iterdir())),4)
        self.restore(m)
        for i in range(75):
            self.assertEqual((self.new/str(i)).read_bytes(),bytes([i%3])*32)

    def test_worker_failure(self):
        with patch.object(s,"store_object",side_effect=OSError), self.assertRaises(OSError):
            self.backup()
        self.assertFalse(list(self.pc.glob("*.bws")))
        self.assertEqual((self.sd/"stages/custom.bin").read_bytes(),b"custom")

    def test_second_drive_failure(self):
        real=s.digest
        def fail(p):
            if p.parent==self.usb:
                raise OSError("unplugged")
            return real(p)
        with patch.object(s,"digest",side_effect=fail),self.assertRaises(OSError):
            self.backup()
        self.assertEqual(len(list(self.pc.glob("*.bws"))),1)
        self.assertEqual((self.sd/"stages"/"custom.bin").read_bytes(),b"custom")

    def test_corruption(self):
        a,b=self.backup()
        (self.pc/"files"/hashlib.sha256(b"custom").hexdigest()).write_bytes(b"bad")
        with self.assertRaises(OSError):
            self.restore(a)
        with self.assertRaises(OSError):
            self.backup()
        self.assertFalse(list(self.new.iterdir()))
        b.write_text("edited")
        with self.assertRaises(ValueError):
            self.restore(b)

    def test_escape(self):
        (self.pc/"files").mkdir(parents=True)
        for name in ["../bad","/bad","D:bad","bad\\path","con","a/../b"]:
            import json
            raw=json.dumps([name,None]).encode()
            m=self.pc/("copy_"+hashlib.sha256(raw).hexdigest()+".bws")
            m.write_bytes(raw)
            with self.assertRaises(ValueError):
                self.restore(m)
        self.assertFalse(list(self.new.iterdir()))

    def test_separate(self):
        with self.assertRaises(ValueError):
            s.snapshot(self.sd,None,self.progress,self.sd/"pc")

if __name__=="__main__":
    unittest.main()
