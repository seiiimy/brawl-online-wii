"""Local Dolphin crash record. Only numeric guest data may cross the log boundary."""
import json
import re
from pathlib import Path

def capture(log, directory):
    hit = re.search(r"Unhandled Exception|Invalid (?:read|write)", log)
    if not hit:
        return None
    # Prefer an exception register block over an earlier access warning.
    pos = log.find("Unhandled Exception")
    if pos == -1:
        pos = hit.start()
    block = log[pos:pos+5000]
    regs = {}
    for name, value in re.findall(
        r"\b(SRR0|SRR1|DAR|DSISR|LR|PC|GPR(?:[12]?\d|3[01]))\s*[:=]?\s*(?:0x)?([0-9a-fA-F]{8})\b",
        block, re.ASCII):
        regs.setdefault(name, int(value, 16))
    frames = re.findall(r"\[BO-Wii\] confirmed frame=([0-9]{1,9})\b",
                        log[max(0,pos-65536):pos])
    report = dict(version=1, kind=2 if block.startswith("Unhandled") else 1,
                  registers=regs, confirmed=list(map(int,frames[-8:])))
    path = Path(directory)/"guest-fault.json"
    with path.with_suffix(".tmp").open("x", encoding="ascii") as out:
        json.dump(report,out,sort_keys=True)
    path.with_suffix(".tmp").replace(path)
    return report
