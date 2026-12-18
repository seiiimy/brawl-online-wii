"""Create worker/launcher.bin from stock boot.elf and the rebuilt, guarded DOL.

Use iGlitch/BrawlModLauncher at a31931d19cb8becef0213c7296b027425e067d16.
Apply console/launcher.patch with git apply --unidiff-zero --ignore-space-change on LF sources.
Build Launcher with devkitPPC. Never upload the original ELF or a game.
A different toolchain requires new reviewed pins, a new wire version and tests.
"""
import hashlib
from pathlib import Path
import sys


def encode(base, fixed):
    index={base[i:i+12]:i for i in range(0,len(base)-11,4)}
    out=bytearray()
    def put(value):
        out.extend(value.to_bytes(4,"big"))
    i=start=0
    while i<len(fixed):
        offset=index.get(fixed[i:i+12])
        if offset is None:
            i+=4
            continue
        n=12
        while i+n<len(fixed) and offset+n<len(base) and fixed[i+n]==base[offset+n]:
            n+=1
        n=n//4*4
        if n<20:
            i+=4
            continue
        put(i-start)
        out.extend(fixed[start:i])
        put(offset)
        put(n)
        i+=n
        start=i
    put(len(fixed)-start)
    out.extend(fixed[start:])
    return out


if __name__=="__main__":
    delta=encode(Path(sys.argv[1]).read_bytes(),Path(sys.argv[2]).read_bytes())
    if hashlib.sha256(delta).hexdigest()!="c320ea3ac20d5fa99bdbe731e56d0d42287e0c1898876f3e2b1d9db0dc9f42d0":
        raise SystemExit("Inputs do not reproduce the tested version. Nothing written.")
    Path(__file__).with_name("launcher.bin").write_bytes(delta)
