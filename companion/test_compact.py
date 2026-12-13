from pathlib import Path
import tempfile, unittest, struct
from unittest.mock import patch
import brawl_sd as sd
import prep_app as app


class Compact(unittest.TestCase):
    def setUp(self):
        scratch=tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root=Path(scratch.name)
        self.input=self.root/"Brawl.nkit.iso"
        self.header=b"RSBE01"+bytes(18)+sd.MAGIC+bytes(228)
        self.input.write_bytes(self.header+bytes(256)+b"NKIT")
        sizes=patch.multiple(sd,BLOCK=32768,PART=65536,SIZE=32768*3)
        sizes.start()
        self.addCleanup(sizes.stop)

    def sample(self):
        data=sd.header(self.header,sd.SIZE)
        data[9]=15
        return data+self.header+bytes(sd.SIZE-256)

    def test_nkit_dispatch(self):
        data=self.sample()
        def fake(cmd,**kw):
            self.assertIn("wbfs:n",cmd)
            self.assertIn("--no-config",cmd)
            self.assertNotIn("--delete-processed",cmd)
            (Path(cmd[cmd.index("--output")+1])/"Brawl.wbfs").write_bytes(data)
            return type("Result",(),{"returncode":0})
        for name in ["Brawl.nkit.iso","Brawl.nkit.gcz","Brawl.rvz"]:
            file=self.root/name
            file.write_bytes(self.input.read_bytes())
            before=file.read_bytes()
            with patch.object(sd,"converter",return_value="nkit"),patch.object(sd.subprocess,"run",fake):
                root=sd.prepare_small(file,self.root)
            parts=sd.check_set(root/"wbfs/RSBE01/RSBE01.wbfs")
            self.assertEqual(b"".join(p.read_bytes() for p in parts),data)
            self.assertEqual(file.read_bytes(),before)

    def test_no_truncate_user_file(self):
        src=self.root/"input.wbfs"
        src.write_bytes(self.sample())
        with self.assertRaisesRegex(ValueError,"Unsafe"):
            sd.split_one(src,self.root,True)
        self.assertEqual(src.read_bytes(),self.sample())

    def test_reject_embedded_nkit(self):
        src=self.root/"input.wbfs"
        data=self.sample()
        data[sd.BLOCK+512:sd.BLOCK+516]=b"NKIT"
        src.write_bytes(data)
        with self.assertRaisesRegex(ValueError,"NKit data"):
            sd.split_one(src,self.root)

    def test_duplicate_block(self):
        src=self.root/"input.wbfs"
        data=self.sample()
        struct.pack_into(">H",data,770,1)
        src.write_bytes(data)
        with self.assertRaisesRegex(ValueError,"block map"):
            sd.split_one(src,self.root)

    def test_bad_update(self):
        with patch.object(app.Path,"home",return_value=self.root),patch.object(app,"fetch",return_value=b"wrong"):
            self.assertIs(app.load_app(),sd)
