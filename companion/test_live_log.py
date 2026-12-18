from pathlib import Path
import json
import socket
import tempfile
import time
import unittest
import live_log as live

class TestLiveLog(unittest.TestCase):
    def test_config(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            plugin=root/"Project+"/"pf"/"plugins"
            plugin.mkdir(parents=True)
            path=plugin/"bo-live.bin"
            key=bytes(range(32))
            def configure(on,ip="192.168.1.2",k=key):
                live.configure(root,None,ip,k,on)
            with self.assertRaises(ValueError): configure(True,"8.8.8.8")
            configure(True)
            self.assertEqual(path.read_bytes(),b"BLC1"+socket.inet_aton("192.168.1.2")+live.tag(key))
            self.assertNotIn(path,list(live.snapshots.files(root)))
            with self.assertRaises(ValueError): configure(False,k=b"x"*32)
            configure(True,"10.0.0.2")
            configure(False)
            self.assertFalse(path.exists())
            path.write_bytes(b"custom")
            with self.assertRaises(ValueError): configure(True)
            self.assertEqual(path.read_bytes(),b"custom")

    def test_stream(self):
        with tempfile.TemporaryDirectory() as folder, socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            key=bytes(range(32))
            receiver=live.Receiver("127.0.0.1",key,folder,test=True)
            def send(seq,marker=live.tag(key),screen=5):
                s.sendto(live.EVENT.pack(b"BLG1",marker,42,seq,3000,180,screen,15,2,3,6,0,17),
                         ("127.0.0.1",live.PORT))
                time.sleep(.06)
            try:
                send(1,bytes(16))
                send(1,screen=255)
                self.assertFalse(receiver.latest)
                receiver.path.write_bytes(b" "*live.LIMIT)
                send(2)
                send(2)
                send(1)
                send(3,screen=1)
            finally:
                receiver.close()
            rows=[json.loads(line) for line in receiver.path.read_text().splitlines()]
            self.assertEqual([r["sequence"] for r in rows],[2,3])
            self.assertEqual([r["screen"] for r in rows],["Match","Menus"])
            self.assertTrue(rows[0]["in_room"])
            self.assertTrue((Path(folder)/"live-previous.jsonl").is_file())
            self.assertFalse(receiver.thread.is_alive())
            self.assertNotIn(live.tag(key).hex(),receiver.path.read_text())

if __name__=="__main__": unittest.main()
