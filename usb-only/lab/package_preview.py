"""Package a non-updating, private Preview app. Never package the loopback build."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse

from preview_module import generate


def package(dol, player, player_sha, target):
    generate(player, player_sha, local=False)
    required = (b"usb:/apps/bo-preview/boot.dol", b"start-test.txt", b"BO USB ?",
                b"Wii Preview 2", b"/apps/brawl-wii-check/preview",
                b"Starting Brawl Online... B to stay here.", b"plugfix/PPOnline.rel",
                bytes.fromhex(player_sha), bytes.fromhex("206ca484 38000001 046ca484 38000000"),
                bytes.fromhex("3d806669 618c7800 9186103c 60000000"))
    if dol.count(player) != 1 or any(x not in dol for x in required):
        raise ValueError("Expected the matching standalone media preview")
    if b"[BO-Local]" in dol or b"127.0.0.1:43323" in dol:
        raise ValueError("A local service build cannot be distributed")
    tag = sha256(dol).hexdigest()
    meta = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<app version="1">
  <name>Brawl Online - Preview 2</name>
  <coder>Hero88go and Seimy</coder>
  <version>Preview 2 {tag[:8]}</version>
  <short_description>Private USB and SD gameplay preview</short_description>
  <long_description>Requires the installed Brawl Online app, Game 4 and Project+ Wii 3.2.1. Opens Online automatically. Hold B to cancel. Uses pf/plugfix for the test modules and preserves the installed plugin.</long_description>
  <ahb_access/>
</app>
"""
    files = {"apps/bo-preview/boot.dol": dol, "apps/bo-preview/meta.xml": meta.encode("utf8")}
    with ZipFile(target, "w") as archive:
        for path, data in files.items():
            entry = ZipInfo(path)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
    with ZipFile(target) as archive:
        assert archive.namelist() == list(files) and archive.testzip() is None
        for name, expected in files.items():
            assert archive.read(name) == expected
    print("DOL SHA256", tag)
    print("ZIP SHA256", sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dol", type=Path)
    ap.add_argument("module", type=Path)
    ap.add_argument("sha256")
    ap.add_argument("target", type=Path)
    args = ap.parse_args()
    package(args.dol.read_bytes(), args.module.read_bytes(), args.sha256, args.target)
