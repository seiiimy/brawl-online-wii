"""Pin one built native preview module to its dedicated, non-updating app."""
import argparse
import hashlib
from pathlib import Path


def generate(data: bytes, expected: str, local: bool) -> str:
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Unexpected gameplay build")
    if not (b"plugfix/PPOnline.rel\0" in data[:8192] and b"0.2.59\0" in data):
        raise ValueError("Build with WII_PREVIEW=1 WII_NATIVE=1 WII_PLAYER=1")
    if b"plugins/PPOnline.rel\0" in data[:8192] or b"bo-test.bin" in data:
        raise ValueError("Normal loader or staging module")
    if local:
        if b"[BO-Local] accepted" not in data or b"127.0.0.1:43323" not in data:
            raise ValueError("Expected a local-only module")
    elif (b"[BO-Local]" in data or b"127.0.0.1:43323" in data
          or b"mm.brawlonline.net" not in data or b"bo-player.bin" not in data):
        raise ValueError("Expected the ordinary player login for this private build")

    def array(name, body):
        rows = (body[i:i+24] for i in range(0, len(body), 24))
        return ("static const Byte " + name + "[]={\n"
                + "".join("    " + "".join(f"0x{x:02x}," for x in row) + "\n" for row in rows)
                + "};\n")

    return array("playerSha", bytes.fromhex(expected)) + array("playerData", data)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("module", type=Path)
    ap.add_argument("sha256")
    ap.add_argument("output", type=Path)
    ap.add_argument("--local", action="store_true")
    args = ap.parse_args()
    header = generate(args.module.read_bytes(), args.sha256, args.local)
    args.output.write_text(header, encoding="ascii", newline="\n")
