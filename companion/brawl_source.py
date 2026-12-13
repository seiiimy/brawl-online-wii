"""Read-only hints for local media. Never choose a write target from a scan."""
import os
import stat
from pathlib import Path

MAGIC = bytes.fromhex("5d1c9ea3")


def identify(path):
    with path.open("rb") as stream:
        header = stream.read(32)
        if path.suffix.lower() == ".wbfs":
            # Standard single-game WBFS. Disc info starts at the first
            # occupied disc-table slot times the WBFS block size.
            if (len(header) != 32 or header[:4] != b"WBFS" or
                    not 9 <= header[8] <= 16 or not 15 <= header[9] <= 26
                    or not header[12]):
                return "unknown"
            stream.seek(header[12] << header[9])
            header = stream.read(32)
    if header[24:28] != MAGIC or not header.startswith(b"RSB"):
        return "unknown"
    return "US" if header[:6] == b"RSBE01" else "region"


def scan(root, budget=2048):
    """Inspect root, wbfs/games and one title level. Skip reparse points."""
    pending = [(Path(root), 0)]
    found = set()
    while pending:
        folder, depth = pending.pop()
        groups = {}
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if budget <= 0:
                        return found | {"partial"}
                    budget -= 1
                    path = Path(entry.path)
                    ext = path.suffix.lower()
                    split = ext.startswith(".wbf") and ext[4:].isascii() and ext[4:].isdigit()
                    image = split or ext in (".iso", ".wbfs")
                    subdir = depth == 1 or (depth == 0 and entry.name.lower() in ("games", "wbfs"))
                    if not image and not subdir:
                        continue
                    info = entry.stat(follow_symlinks=False)
                    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                        continue
                    if subdir and stat.S_ISDIR(info.st_mode):
                        pending.append((path, depth + 1))
                    elif image and stat.S_ISREG(info.st_mode):
                        if ext == ".wbfs" or split:
                            parts = groups.setdefault(path.stem.casefold(), set())
                            if split and (ext[4] == "0" or not info.st_size):
                                found.add("gap")
                            parts.add(int(ext[4:]) if split else 0)
                        if not split:
                            found.add(identify(path))
            for parts in groups.values():
                if max(parts) + 1 != len(parts):
                    found.add("gap")
                elif len(parts) > 1:
                    found.add("split")
        except OSError:
            found.add("partial")
    return found


def describe(found):
    lines = []
    if "US" in found:
        lines.append("US Brawl header found (RSBE01). Boot and completeness untested.")
    if "region" in found:
        lines.append("Another RSB game ID found. Project+ needs US Brawl (RSBE01).")
    if "unknown" in found:
        lines.append("Unrecognized ISO or WBFS. A filename alone cannot verify Brawl.")
    if "gap" in found:
        lines.append("WBFS part missing, empty or misnamed. Check the main .wbfs and numbered parts in the same folder.")
    elif "split" in found:
        lines.append("Numbered WBFS parts found. Keep all parts together. Completeness unverified.")
    if "partial" in found:
        lines.append("Scan incomplete. Check the drive before setup.")
    return " ".join(lines) or "No image found in the root, wbfs or games (one title folder deep)."


def check_sd(root):
    result = scan(root)
    if result:
        raise ValueError(describe(result) + " Setup stopped before writing. "
                         "Use a separate FAT32 SD for Project+ and a Brawl disc or configured USB drive for the game.")
