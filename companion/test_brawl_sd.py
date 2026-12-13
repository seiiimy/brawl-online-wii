import tempfile, unittest, struct
from pathlib import Path
from unittest.mock import patch
import brawl_sd as sd


class Preparation(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.source=self.root/"game.iso"
        self.disc=b"RSBE01"+bytes(18)+sd.MAGIC+bytes(228)
        self.data=self.disc+bytes(2048-256)+bytes(2048)+b"x"*2048+bytes(512)
        self.source.write_bytes(self.data)
        sizes=patch.multiple(sd,BLOCK=2048,PART=4096,SIZE=len(self.data))
        sizes.start()
        self.addCleanup(sizes.stop)

    def test_compact_round_trip(self):
        root=sd.stage(self.source,self.root,True)
        parts=sd.check_set(root/"wbfs/RSBE01/RSBE01.wbfs")
        raw=b"".join(p.read_bytes() for p in parts)
        table=struct.unpack_from(">4H",raw,768)
        self.assertEqual(table,(1,0,2,0))
        rebuilt=b"".join(raw[i*2048:i*2048+2048] if i else bytes(2048) for i in table)
        self.assertEqual(rebuilt[:len(self.data)],self.data)
        self.assertEqual(self.source.read_bytes(),self.data)

    def test_missing_part(self):
        root=sd.stage(self.source,self.root)
        first=root/"wbfs/RSBE01/RSBE01.wbfs"
        first.with_suffix(".wbf1").unlink()
        with self.assertRaisesRegex(ValueError,"Missing .wbf1"):
            sd.check_set(first)

    def test_select_middle(self):
        root=sd.stage(self.source,self.root)
        again=sd.prepare(root/"wbfs/RSBE01/RSBE01.wbf1",self.root)
        self.assertEqual(len(sd.check_set(again/"wbfs/RSBE01/RSBE01.wbfs")),3)

    def test_rvz(self):
        src=self.root/"Brawl.rvz"
        src.write_bytes(b"fixture")
        def fake(cmd):
            self.assertIn("-s",cmd)
            Path(cmd[cmd.index("-o")+1]).write_bytes(self.data)
            return type("Result",(),{"returncode":0})
        with patch.object(sd.shutil,"which",return_value="dolphin-tool"),patch.object(sd.subprocess,"run",fake):
            root=sd.prepare(src,self.root)
        self.assertEqual(src.read_bytes(),b"fixture")
        self.assertEqual(len(sd.check_set(root/"wbfs/RSBE01/RSBE01.wbfs")),2)

    def test_reject_bad_inputs(self):
        for ext in (".rar",".7z",".zip",".txt",".wbfs",".iso"):
            p=self.root/("bad"+ext)
            p.write_bytes(b"RSBP01"+self.data[6:])
            with self.assertRaises(ValueError):
                sd.prepare(p,self.root)
