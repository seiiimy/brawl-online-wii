"""A successful subprocess alone cannot certify a mixed run."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import mixed_matrix as matrix


class MixedGate(unittest.TestCase):
    def test_partial_rematch_keeps_both_traces(self):
        from stock_pair import split_evidence
        with tempfile.TemporaryDirectory() as root:
            ev=Path(root)
            (ev/"0").mkdir()
            (ev/"0/network.log").write_text("first[BO-Wii] rematch game=2simulation aborted")
            (ev/"pc-passes.bin.host.m0").write_bytes(b"game one")
            split_evidence(ev)
            self.assertEqual((ev/"game1/0/network.log").read_text(),"first")
            self.assertEqual((ev/"game2/0/network.log").read_text(),"simulation aborted")
            self.assertEqual((ev/"game1/pc-passes.bin.host.m0").read_bytes(),b"game one")
            self.assertFalse(list((ev/"game2").glob("pc-passes*")))

    def test_reject_faults_after_matching_samples(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/"0"
            path.mkdir()
            raw=f"Evidence {root}\nPASS both sessions retained and PC survives game logout\nPASS desktop barrier\n"
            trace=dict(differences=0, missingFrames=0, rngDifferences=0)
            pads=dict(firstMismatch=None, compared=720)
            with patch.object(matrix,"audit",return_value=trace), \
                 patch.object(matrix,"pad_checks",return_value=pads), \
                 patch.object(matrix,"check_journal",return_value={}):
                start="desktop started ms=450 syncs=4\n"
                def run(log, suffix="", code=0):
                    (path/"network.log").write_text(log)
                    return matrix.summarize(code,raw+suffix)["passed"]
                self.assertTrue(run(start))
                self.assertFalse(run(start,code=1))
                self.assertFalse(run(start,"Desktop memory Invalid read PC = 0x800cd284."))
                for status in ("","task mismatch","simulation aborted","desktop start failed",
                               "Unhandled Exception","Invalid read","Invalid write",start):
                    with self.subTest(status=status):
                        self.assertFalse(run(start+status if status else ""))


if __name__=="__main__":
    unittest.main()
