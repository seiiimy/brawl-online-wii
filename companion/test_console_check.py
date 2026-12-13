import hmac
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import console_check as c

class Check(unittest.TestCase):
    key=bytes(range(32))
    def request(self,kind=b"BWL1",version=1):
        body=struct.pack(">4sI8s4I",kind,version,b"12345678",120,100,200,0)
        return body+hmac.digest(self.key,body,"sha256")

    def test_auth(self):
        req=self.request()
        for offset in range(len(req)):
            bad=bytearray(req)
            bad[offset]^=1
            with self.assertRaises(ValueError):
                c.response(bad,self.key,b"u"*500,self.fail)
        for size in range(len(req)):
            with self.assertRaises(ValueError):
                c.response(req[:size],self.key,b"u"*500,self.fail)

    def test_versions(self):
        for v in (1,2,3):
            records=[]
            reply=c.response(self.request(version=v),self.key,b"d"*500,records.append)
            self.assertEqual(reply[20:-32],b"d"*500 if v<c.VERSION else b"")
            self.assertEqual(reply[8:16],b"12345678")
            self.assertEqual(reply[-32:],hmac.digest(self.key,reply[:-32],"sha256"))
            self.assertEqual(records,[dict(build=v,count=120,saveTicks=100,restoreTicks=200,failures=0)])
        c.response(self.request(b"BWU1"),self.key,b"d"*500,self.fail)
        with self.assertRaises(ValueError):
            c.response(self.request(b"BAD1"),self.key,b"d"*500,self.fail)

    def test_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            assets=base/"assets"
            assets.mkdir()
            (assets/"boot.dol").write_bytes(b"a"*500)
            (assets/"mbedtls-LICENSE.txt").write_bytes(b"license")
            def install(ip="192.168.2.1",logs=False):
                return c.install(base,None,ip,self.key,logs,assets)
            with self.assertRaises(ValueError):
                install("8.8.8.8")
            folder=install()
            from xml.etree import ElementTree
            xml=ElementTree.parse(folder/"meta.xml")
            self.assertEqual(xml.findtext("version"),str(c.VERSION))
            icon=(folder/"icon.png").read_bytes()
            self.assertEqual(icon[:8],b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II",icon[16:24]),(128,48))
            self.assertEqual(icon,c.ICON)
            import re
            header=Path(__file__).resolve().parents[1]/"console"/"check_icon.h"
            raw=bytes.fromhex("".join(re.findall(r"\\x([0-9a-fA-F]{2})",header.read_text())))
            self.assertEqual(icon,raw)
            (folder/"icon.png").write_bytes(b"existing icon")
            self.assertEqual((folder/"pair.bin").read_bytes()[-4:],bytes(4))
            (assets/"boot.dol").write_bytes(b"b"*500)
            install(logs=True)
            self.assertEqual((folder/"icon.png").read_bytes(),b"existing icon")
            self.assertEqual((folder/"pair.bin").read_bytes()[-1],1)
            self.assertEqual((folder/"previous.dol").read_bytes(),b"a"*500)
            self.assertEqual((folder/"boot.dol").read_bytes(),b"b"*500)
            marker=folder/"installed.bin"
            self.assertEqual(marker.read_bytes(),c.VERSION.to_bytes(4,"big"))
            install(logs=False)
            self.assertEqual((folder/"previous.dol").read_bytes(),b"a"*500)
            (assets/"boot.dol").write_bytes(b"c"*500)
            for invalid in (b"bad",(c.VERSION+1).to_bytes(4,"big")):
                marker.write_bytes(invalid)
                before={p.name:p.read_bytes() for p in folder.iterdir()}
                with self.assertRaises(ValueError):
                    install(logs=True)
                self.assertEqual(before,{p.name:p.read_bytes() for p in folder.iterdir()})
            marker.unlink()
            (folder/"meta.xml").write_bytes(b"different")
            with self.assertRaises(ValueError):
                install()
            with patch.object(c,"verify_volume",side_effect=ValueError):
                with self.assertRaises(ValueError):
                    install()

if __name__=="__main__":
    unittest.main()
