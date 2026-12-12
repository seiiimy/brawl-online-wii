"""Stock fixture scoring and refusal to report ambiguous matches."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from stock_stats import outcome, report

def sample(stocks="3,3", damage="41000000,40400000"):
    return f"final frame=3814 stage=1 stocks={stocks} damage={damage}\ngame set frame=3814"

class Scores(unittest.TestCase):
    def test_stocks_take_priority(self):
        self.assertEqual(outcome(sample("4,3"))[-1],0)
        self.assertEqual(outcome(sample("1,4"))[-1],1)

    def test_timeout(self):
        self.assertEqual(outcome(sample())[-1],1)
        self.assertEqual(outcome(sample(damage="00000000,41000000"))[-1],0)

    def test_draw(self):
        self.assertIsNone(outcome(sample("0,0"))[-1])
        self.assertIsNone(outcome(sample(damage="40800000,40800000"))[-1])

    def test_invalid(self):
        for log in ("",sample()*2,sample("5,1"),sample(damage="7fc00000,00000000"),
                    sample().replace("set frame=3814","set frame=3815")):
            with self.assertRaises(ValueError):
                outcome(log)

    @patch("stock_stats.request")
    def test_disagreement_never_posts(self,send):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for i in (0,1):
                seat=root/str(i)
                seat.mkdir()
                (seat/"network.log").write_text(sample("3,4" if i else "4,3"))
            for ids in ([None,None],[("a","1"),("b","2")],[("a","1"),("a","1")],
                        [("a","1"),("a","2")]):
                with self.assertRaises(ValueError):
                    report(root,ids,[],"direct")
        send.assert_not_called()

if __name__=="__main__":
    unittest.main()
