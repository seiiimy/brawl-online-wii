import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zlib

import snapshots
import wii_account as link


class TestChatKey(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.folder=self.root/"Project+/pf/plugins"
        self.folder.mkdir(parents=True)
        self.path=self.folder/"bo-chat.bin"
        for name in ("verify_volume",):
            mock=patch.object(link,name); mock.start(); self.addCleanup(mock.stop)

    def names(self):
        return sorted(p.name for p in self.folder.iterdir())

    def test_format(self):
        data=link.chat_key()
        self.assertEqual((len(data),data[:4]),(72,b"BWC1"))
        self.assertEqual(zlib.crc32(data[:68]),int.from_bytes(data[68:],"big"))
        self.assertTrue(link.chat_valid(data))
        self.assertNotEqual(data,link.chat_key())
        for bad in (data[:-1],data+b"\0",b"BWC2"+data[4:],data[:40]+bytes([data[40]^1])+data[41:]):
            self.assertFalse(link.chat_valid(bad))

    def test_made_once(self):
        self.assertTrue(link.ensure_chat(self.root,None))
        first=self.path.read_bytes()
        self.assertTrue(link.chat_valid(first))
        self.assertTrue(link.ensure_chat(self.root,None))
        self.assertEqual(self.path.read_bytes(),first)
        self.assertEqual(self.names(),["bo-chat.bin"])

    def test_damaged_is_replaced(self):
        for bad in (b"",b"x"*72,link.chat_key()[:50]):
            self.path.write_bytes(bad)
            self.assertTrue(link.ensure_chat(self.root,None))
            self.assertTrue(link.chat_valid(self.path.read_bytes()))
            self.assertEqual(self.names(),["bo-chat.bin"])

    def test_failure_is_quiet_and_leaves_nothing(self):
        with patch.object(link.os,"replace",side_effect=OSError):
            self.assertFalse(link.ensure_chat(self.root,None))
        self.assertEqual(self.names(),[])
        self.path.parent.rmdir()
        self.assertFalse(link.ensure_chat(self.root,None))

    def link(self):
        class Account:
            _staging=False
            def game_identity(self):
                return {"uid":"11111111-1111-4111-8111-111111111111","playKey":"k"*40,"connectCode":"ALIC#4","displayName":"Alice"}
        with patch.object(link,"require_player_build"),patch.object(link,"build_key",return_value="Project+:"+"0"*32):
            link.link(Account(),self.root,None,backup=False)

    def test_link_makes_it_and_unlink_keeps_it(self):
        (self.folder/"PPOnline.rel").write_bytes(b"x")
        self.link()
        key=self.path.read_bytes()
        self.assertTrue(link.chat_valid(key))
        link.unlink(self.root,None)
        self.assertEqual(self.path.read_bytes(),key)
        self.link()
        self.assertEqual(self.path.read_bytes(),key)

    def test_a_link_stands_without_it(self):
        (self.folder/"PPOnline.rel").write_bytes(b"x")
        with patch.object(link,"chat_key",side_effect=OSError):
            self.link()
        self.assertTrue((self.folder/"bo-player.bin").exists())
        self.assertFalse(self.path.exists())

    def test_never_in_a_backup(self):
        link.ensure_chat(self.root,None)
        (self.folder/".bo-chat-left").write_bytes(b"x")
        (self.folder/"PPOnline.rel").write_bytes(b"x")
        self.assertEqual([p.name for p,folder in snapshots.files(self.root) if not folder],["PPOnline.rel"])


if __name__=="__main__":
    unittest.main()
