"""Replay the sanitized stock pair traces stored in the Wii repository."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from check_match import compare

class Evidence(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((Path(__file__).resolve().parents[3]/"stock-results.json").read_text())
        self.good=self.data["unrankedAnchor"]

    def replay(self, pair):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            for i, rows in enumerate(pair):
                seat=Path(temp,str(i))
                seat.mkdir()
                (seat/"network.log").write_text(chr(10).join(rows),encoding="utf8")
            compare(Path(temp))

    def test_fixed(self):
        self.replay(self.good)
        self.replay(self.data["directAnchorJitter"])
        self.replay(self.data["directNewAccounts"])
        self.replay(self.data["unrankedHistoryJitter"])
        self.replay(self.data["directControllerHistory"])

    def test_old_divergence(self):
        with self.assertRaisesRegex(ValueError,"3330, 0"):
            self.replay(self.data["unrankedPose"])

    def test_matching_gaps(self):
        for prefix in ("play=2400 ", "state frame=2100 ", "pose frame=3330 ", "fighter port=1 "):
            with self.subTest(prefix=prefix), self.assertRaises(ValueError):
                self.replay([[x for x in rows if not x.startswith(prefix)] for rows in self.good])

    def test_conflicting_duplicate(self):
        rows=self.good[0]
        i=next(i for i,x in enumerate(rows) if x.startswith("pose frame=3330 "))
        rows.insert(i,rows[i].replace("x=","x=1"))
        with self.assertRaisesRegex(ValueError,"conflicting samples"):
            self.replay(self.good)

    def test_missing_return(self):
        with self.assertRaisesRegex(ValueError,"return to character select"):
            self.replay([[x for x in rows if not x.startswith("screen=2 ")] for rows in self.good])

if __name__=="__main__":
    unittest.main()
