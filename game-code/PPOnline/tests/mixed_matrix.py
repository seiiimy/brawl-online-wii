"""Serial mixed-game tests using disposable accounts and controlled opponents.

From PPOnline, after building the native staging REL and loopback services.
Set the same environment as test_wii_staging.py. Keep raw evidence local.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from mixed_trace import audit, pad_checks

STAGES = (1, 2, 3, 4, 5, 6, 9, 12, 13, 28, 31, 33, 35, 45, 46)


def summarize(code, raw):
    rec = dict(exitCode=code, passed=False)
    found = re.search(r"^Evidence (.+)$", raw, re.M)
    if not found:
        raise RuntimeError("Staging failed before launching a pair. Inspect the local log.")
    ev = Path(found[1])
    log = (ev / "0/network.log").read_text()
    rec["desktopWarningPCs"] = sorted(set(re.findall(
        r"PC = (0x[0-9a-fA-F]{8})", "\n".join(x for x in raw.splitlines() if x.startswith("Desktop memory ")))))
    rec["nativeFault"] = any(x in log for x in ("Unhandled Exception", "Invalid read", "Invalid write")) or "Wii memory fault" in raw
    rec["taskMismatch"] = "task mismatch" in log
    rec["gameSet"] = "Desktop end " in raw and "final frame=" in log
    rec["history"] = "four histories" in raw
    rec["sessions"] = "PC survives game logout" in raw
    rec["classic"] = "Classic tick, early used and queued" in raw
    rec["construction"] = [list(map(int,x)) for x in re.findall(r"construct stage=(\d+) variant=(\d+)", log)]
    rec["relay"] = [list(map(int,x)) for x in re.findall(
        r"Relay packets to each side and dropped \[(\d+), (\d+), (\d+)\]", raw)]
    rec["waits"] = [list(map(int,x)) for x in re.findall(
        r"control tick=(\d+) .*?waited=(\d+) totalMs=(\d+) peakMs=(\d+)", log)]
    try:
        trace = rec["trace"] = audit(ev)
        pads = rec["pads"] = pad_checks(ev)
        rec["sampleAgreement"] = (not any(trace[k] for k in ("differences", "missingFrames", "rngDifferences"))
                                  and pads["firstMismatch"] is None and pads["compared"] >= 360)
    except (ValueError, KeyError, IndexError, OSError):
        rec["sampleAgreement"] = False
    rec["passed"] = bool(code == 0 and rec["sampleAgreement"] and rec["sessions"]
                          and not rec["nativeFault"] and "PASS desktop barrier" in raw)
    return rec


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--stages", nargs="+", type=int, choices=STAGES, default=STAGES)
    parser.add_argument("--full-set", action="store_true")
    parser.add_argument("--desktop-host", action="store_true", help="Use Direct for desktop host picks")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    rel = Path(os.environ["PPHARNESS_PLUGIN"])
    digest = sha256(rel.read_bytes()).hexdigest()
    results = []
    for i, stage in enumerate(args.stages):
        if sha256(rel.read_bytes()).hexdigest() != digest:
            raise RuntimeError("Staging build changed during the matrix")
        flags = ["--stock", "--new-accounts", "--desktop", "--desktop-menu", "--stream",
                 "--both-pads", f"--stage-{stage}"]
        flags.extend(["--pc-host"] if args.desktop_host else ["--wii-host", "--unranked"])
        if i & 1:
            flags.append("--classic")
        if i & 2:
            flags.append("--jitter")
        if args.full_set:
            flags.append("--full-set")
        print(f"Starting stage {stage}", flush=True)
        proc = subprocess.run([sys.executable, "-u", "tests/test_wii_staging.py", *flags],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                              encoding="utf8", errors="replace", env=dict(os.environ, PYTHONUTF8="1"))
        (args.out / f"local-{i}.log").write_text(proc.stdout, encoding="utf8")
        row = summarize(proc.returncode, proc.stdout)
        row.update(stage=stage, flags=flags)
        if not row["construction"] or row["construction"][0][0] != stage:
            row["passed"] = False
        results.append(row)
        path = args.out / "matrix.json"
        path.with_suffix(".tmp").write_text(json.dumps(dict(rel=digest, results=results), indent=2)+"\n")
        path.with_suffix(".tmp").replace(path)
        print(stage, "pass", row["passed"], "samples agree", row["sampleAgreement"],
              "native fault", row["nativeFault"], "scheduler mismatch", row["taskMismatch"], flush=True)
    return int(not all(x["passed"] for x in results))


if __name__ == "__main__":
    sys.exit(main())
