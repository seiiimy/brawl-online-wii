from pathlib import Path
import hmac,struct,sys,tempfile,unittest
from unittest.mock import patch
from types import SimpleNamespace
import console_check as c
import updates as u

class Updates(unittest.TestCase):
    key=bytes(range(32))
    def request(self,v,kind=b"BWG1",count=0):
        body=struct.pack(">4sI8s4I",kind,v,b"12345678",count,0,0,0)
        return body+hmac.digest(self.key,body,"sha256")

    def test_game(self):
        game=b"BWG1"+(4).to_bytes(4,"big")+b"g"*400
        for v in (0,1,3,4,5):
            reply=c.response(self.request(v),self.key,b"d"*400,self.fail,game)
            self.assertEqual(reply[20:-32],game[8:] if v<4 else b"")
            self.assertEqual(reply[-32:],hmac.digest(self.key,reply[:-32],"sha256"))
        self.assertEqual(c.response(self.request(0),self.key,b"x",self.fail)[20:-32],b"")
        for bad in (game[:100],b"BWC1"+game[4:],b"BWG1"+bytes(500),game+bytes(u.MAX)):
            with self.assertRaises(ValueError):
                c.response(self.request(1),self.key,b"x",self.fail,bad)
        with self.assertRaises(ValueError):
            c.response(self.request(1,count=1),self.key,b"x",self.fail,game)
        response=c.response(self.request(3,b"BWU1"),self.key,(4,b"z"*350),self.fail,game)
        self.assertEqual(response[20:-32],b"z"*350)

    @unittest.skipUnless(sys.platform=="win32","Windows CNG")
    def test_cng(self):
        if not (c.ASSETS/"boot.sig").exists(): self.skipTest("Build assets needed")
        signed=b"BWC1"+c.VERSION.to_bytes(4,"big")+(c.ASSETS/"boot.sig").read_bytes()+c.executable(c.ASSETS)
        self.assertEqual(u.verify(signed,b"BWC1"),c.VERSION)
        for index in (0,7,9,72,-1):
            bad=bytearray(signed)
            bad[index]^=1
            with self.assertRaises(ValueError): u.verify(bytes(bad),b"BWC1")
        with self.assertRaises(ValueError): u.verify(b"BWG1"+signed[4:],b"BWG1")

    def test_cache(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(u,"latest",return_value={}), \
                patch.object(u,"verify",side_effect=lambda blob,kind:blob[7]):
            base=Path(tmp)
            source=base/"dist"
            source.mkdir()
            cached=base/"game.bwg"
            cached.write_bytes(b"BWG1"+bytes([0,0,0,8])+bytes(400))
            (source/"game.bwg").write_bytes(b"BWG1"+bytes([0,0,0,3])+bytes(400))
            s=SimpleNamespace(game=None)
            u.refresh(s,False,base,source)
            self.assertIsNone(s.game)
            u.refresh(s,True,base,source)
            self.assertEqual(s.game[7],8)
            self.assertEqual(cached.read_bytes(),s.game)
