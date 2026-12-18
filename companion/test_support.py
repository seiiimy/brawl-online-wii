"""Exercise the actual read-only Windows support command on synthetic reports."""
import json, os, subprocess, tempfile, unittest
from pathlib import Path

@unittest.skipUnless(os.name=="nt","Windows support script")
class Support(unittest.TestCase):
    def test_export(self):
        script=Path(__file__).with_name("WiiSupport.ps1").resolve()
        with tempfile.TemporaryDirectory() as t:
            base=Path(t)/"BrawlWii"/"check"
            base.mkdir(parents=True)
            (base/"pair.key").write_text("private-test-value")
            path=base/"latest.json"
            def snapshot():
                raw=subprocess.check_output(["powershell.exe","-NoProfile","-NonInteractive",
                    "-File",str(script)],env=dict(os.environ,LOCALAPPDATA=t),text=True)
                self.assertNotIn("private-test-value",raw)
                self.assertNotIn(t,raw)
                return json.loads(raw)
            self.assertEqual(snapshot()["timingStatus"],"missing")
            data=dict(build=3,count=120,saveTicks=510,restoreTicks=580,failures=0,
                      extra="private-test-value")
            path.write_text(json.dumps(data))
            out=snapshot()
            self.assertEqual(out["checkerTiming"]["count"],120)
            self.assertTrue(out["pairingFilePresent"])
            for bad in ("private-test-value",121):
                data["count"]=bad
                path.write_text(json.dumps(data))
                self.assertEqual(snapshot()["timingStatus"],"unreadable")
            self.assertEqual((base/"pair.key").read_text(),"private-test-value")
