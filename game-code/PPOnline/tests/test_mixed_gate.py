"""A successful subprocess alone cannot certify a mixed run."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import mixed_matrix as matrix


class MixedGate(unittest.TestCase):
    def test_missing_network_log(self):
        with tempfile.TemporaryDirectory() as d:
            for code in (0,1):
                raw=f"Evidence {d}\nTcl_AsyncDelete: async handler deleted by the wrong thread"
                row=matrix.summarize(code, raw)
                self.assertEqual(row["runnerError"],"Tk thread cleanup")
                self.assertFalse(row["passed"])
                self.assertFalse(row["games"])
                self.assertIsNone(row["nativeFault"])

    def test_sparse_capture(self):
        rows=[f"[BO-Wii] sparse tick={t+d} depth={d} image=1409024 hot=310 "
              f"bytes={600000+d} peak=400000 scan=100 build=400 init=300\n"
              for t in (240,540) for d in (4,6,7)]
        log="".join(rows)
        self.assertEqual(len(matrix.sparse_windows(log,548)),6)
        self.assertEqual(len(matrix.sparse_windows("".join(rows[:4]),546)),4)
        for invalid in ("",log+rows[0],log.replace(rows[2],""),
                        log+"[BO-Wii] sparse rejected tick=536 step=0",
                        log.replace("600006","753665"),log.replace("600006","600003"),
                        log.replace("hot=310","hot=800"),log.replace("peak=400000","peak=0"),
                        log.replace("depth=6","depth=7"),log.replace("init=300","init=301",1)):
            with self.assertRaises(ValueError):
                matrix.sparse_windows(invalid,548)

    def test_round_totals(self):
        sample=("delay setting=-1 ping=80 frames=1 lead=0 early=1\n"
                "totals ticks=4 startup=50 peak=35 over16=2 over33=1 waited=3 ms=105\n"
                "prediction repeat=2 misses=1 helped=2 hurt=1 hints=3 sent=4 taken=2 queued=2\n"
                + "".join(f"confirmed frame={i} hash=01\n" for i in range(4)))
        totals=matrix.round_totals(sample)
        self.assertEqual(totals["waitAfterStartMs"],55)
        self.assertEqual(totals["misses"],1)
        for a,b in (("ticks=4","ticks=3"),("frame=2","frame=1"),("over33=1","over33=0"),
                    ("early=1","early=0"),("lead=0","lead=1"),("hints=3","hints=0"),
                    ("misses=1","misses=2"),("ms=105","ms=100"),("totals","partial")):
            with self.subTest(a=a),self.assertRaises(ValueError):
                matrix.round_totals(sample.replace(a,b))

    def test_refresh(self):
        import json
        from desktop_peer import refresh_sample
        with tempfile.TemporaryDirectory() as root:
            ev=Path(root)
            original=[[120,0],[121,2]]
            latest=[[n,0] for n in range(120,129)]
            path=ev/"frames.json"
            path.write_text(json.dumps(original))
            for bad in ([],latest[:-1],latest[1:],latest[:1]+latest,latest[:1]+latest[2:]):
                with self.assertRaises(ValueError):
                    refresh_sample(ev,bad)
                self.assertEqual(json.loads(path.read_text()),original)
            refresh_sample(ev,latest)
            self.assertEqual(json.loads(path.read_text()),latest[:2])
            self.assertEqual(json.loads((ev/"frames-before-refresh.json").read_text()),original)

    def test_lookup_collisions(self):
        from mixed_trace import check_lookups
        a="lookup p=0 entry=00010000 object=00010056 same=1 type=abcd"
        b="lookup p=1 entry=00020001 object=00010063 same=1 type=abcd"
        check_lookups(a+"\n"+b)
        for other in ("",a,b+b,b.replace("same=1","same=0"),
                      b.replace("10063","10056"),b.replace("20001","10000")):
            with self.assertRaises(ValueError):
                check_lookups(a+"\n"+other)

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
                self.assertFalse(matrix.summarize(0,raw,sparse=True)["passed"])
                self.assertFalse(run(start+"[BO-Wii] sparse unavailable tick=230"))
                self.assertTrue(run(start))
                self.assertFalse(run(start,code=1))
                candidate="\nDesktop test REL SHA256 "+"b"*64+"\n"
                success="Desktop diagnostic 0 memory warnings []\n"
                self.assertTrue(run(start,candidate+success))
                for bad in (candidate,candidate+success*2,candidate+success.replace("0","1"),
                            candidate+success+"Desktop memory Unhandled Exception",
                            candidate.replace("bbb","ZZZ")+success):
                    self.assertFalse(run(start,bad))
                self.assertFalse(run(start,"Desktop memory Invalid read PC = 0x800cd284."))
                for status in ("","task mismatch","simulation aborted","desktop start failed",
                               "Unhandled Exception","Invalid read","Invalid write",start):
                    with self.subTest(status=status):
                        self.assertFalse(run(start+status if status else ""))


if __name__=="__main__":
    unittest.main()
