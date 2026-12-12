import unittest,tempfile,json
from pathlib import Path
import snapshots,recovery

class Recovery(unittest.TestCase):
    def test_invalid_fat_entry(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/"apps/brawl-wii-check"
            folder.mkdir(parents=True)
            with patch.object(Path,"iterdir",return_value=iter([folder/"bad?filename"])):
                with self.assertRaisesRegex(ValueError,"Recover files"):
                    snapshots.check_card(Path(d))
            self.assertEqual(list(folder.iterdir()),[])

    def test_pc_only(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)/"Backups"
            src=Path(d)/"source"
            src.mkdir()
            (src/"custom").write_bytes(b"stage")
            m=snapshots.snapshot(src,None,lambda *a:None,base)
            src.rename(Path(d)/"unplugged")
            out,n,k,p=recovery.recover(m,print,base)
            self.assertEqual((n,k,p),(1,0,False))
            self.assertEqual((out/"Files/custom").read_bytes(),b"stage")
            part=base/"old.partial"
            part.write_bytes(m.read_bytes()+b'["../escape",null]\n["bad?name",null]\n["missing","'+b'0'*64+b'"]\n["bad')
            second,n,k,p=recovery.recover(part,print,base)
            self.assertEqual((n,k,p),(1,4,True))
            self.assertNotEqual(out,second)
            self.assertFalse((second/"escape").exists())
            m.write_bytes(m.read_bytes()+b"x")
            with self.assertRaises(ValueError): recovery.recover(m,print,base)
