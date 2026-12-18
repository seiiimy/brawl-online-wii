"""Read-only release checks for the media/repair draft. Never deploys or signs."""
import argparse
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

import channel
import console_check as check
import updates


def check_candidate(folder, live=False):
    package = (folder / "checker.bwc").read_bytes()
    game = (folder / "game.bwg").read_bytes()
    version = updates.verify(package, b"BWC1")
    game_version = updates.verify(game, b"BWG1")
    if version <= 7:
        raise ValueError("Do not reuse the preview 12 checker counter")
    if version != check.VERSION or ET.fromstring(check.META).findtext("version") != str(version):
        raise ValueError("Align console_check.VERSION and META with this checker")
    if package[8:72] != (check.ASSETS / "boot.sig").read_bytes() or package[72:] != (check.ASSETS / "boot.dol").read_bytes():
        raise ValueError("Signed checker differs from the Windows build inputs")
    pin = hashlib.sha256(package[8:]).hexdigest()
    if '"' + pin + '"' not in Path(check.__file__).read_text(encoding="utf8"):
        raise ValueError("Update the bundled checker digest in console_check.py")
    notes = (folder / "notes.md").read_text(encoding="utf8")
    for name in ("checker.bwc", "game.bwg", "NOTICES.txt", "dist/BrawlWiiSetupCheck.exe",
                 "dist/BrawlWiiRecover.exe", "BrawlWii-Mac-Manual.zip"):
        file = folder / name
        if name in ("dist/BrawlWiiRecover.exe", "BrawlWii-Mac-Manual.zip") and not file.exists():
            continue
        if not file.is_file() or not file.stat().st_size:
            raise ValueError("Missing or empty release asset: " + name)
        with file.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() not in notes:
                raise ValueError("Missing digest in notes.md for " + name)
    if live:
        current = channel.current(b"BWC1")
        if version <= int.from_bytes(current[4:8], "big"):
            raise ValueError("Candidate must be newer than the current checker")
        if game != channel.current(b"BWG1"):
            raise ValueError("Unexpected game change in this checker-only release")
    return game_version, version


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--compare-live", action="store_true", help="Read signed live packages without publishing")
    args = parser.parse_args()
    g, c = check_candidate(args.folder, args.compare_live)
    print(f"Package checks passed for Game {g}, Wii Check {c}. No deployment performed.")
