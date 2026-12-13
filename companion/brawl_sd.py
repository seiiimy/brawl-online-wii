"""Stage a lossless, split, single-disc WBFS copy of a full US Brawl ISO."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import struct
import tempfile

SIZE = 8511160320
BLOCK = 1 << 21
PART = 1 << 30
MAGIC = bytes.fromhex("5d1c9ea3")


def header(disc, size):
    if len(disc) != 256 or disc[:6] != b"RSBE01" or disc[24:28] != MAGIC:
        raise ValueError("Select the original US Brawl Wii ISO (RSBE01), not an RVZ or a renamed file.")
    if size != SIZE:
        raise ValueError("Expected a full dual-layer ISO of 8,511,160,320 bytes. Check the original dump.")
    count = (size + BLOCK - 1) // BLOCK
    data = bytearray(BLOCK)
    struct.pack_into(">4sIBBxxB", data, 0, b"WBFS", (count+1)*BLOCK//512, 9, 21, 1)
    data[512:768] = disc
    for i in range(count):
        struct.pack_into(">H", data, 768 + i*2, i+1)
    return data


def stage(source, destination):
    source = Path(source).resolve(strict=True)
    destination = Path(destination).resolve(strict=True)
    if not source.is_file() or source.suffix.lower() != ".iso":
        raise ValueError("Choose the .iso on the computer.")
    with source.open("rb") as stream:
        meta = header(stream.read(256), os.fstat(stream.fileno()).st_size)
        stream.seek(0)
        total = struct.unpack_from(">I", meta, 4)[0]*512
        if shutil.disk_usage(destination).free < total + 64*1024**2:
            raise ValueError("Free 9 GB on the computer first.")
        root = Path(tempfile.mkdtemp(prefix="Brawl-SD-", dir=destination))
        temp = root/"incomplete"
        temp.mkdir()
        print("Staging in", root, flush=True)
        remaining = SIZE
        for index, start in enumerate(range(0, total, PART)):
            name = "RSBE01.wbf" + (str(index) if index else "s")
            path = temp/name
            digest = hashlib.sha256()
            with path.open("xb") as out:
                for offset in range(start, min(start+PART,total), BLOCK):
                    if offset == 0:
                        block = meta
                    else:
                        block = stream.read(min(BLOCK,remaining))
                        if len(block) != min(BLOCK,remaining):
                            raise ValueError("Source read stopped early. Do not copy the incomplete folder.")
                        remaining -= len(block)
                        block = block.ljust(BLOCK,b"\0")
                    out.write(block)
                    digest.update(block)
                out.flush()
                os.fsync(out.fileno())
            check = hashlib.sha256()
            with path.open("rb") as test:
                for chunk in iter(lambda: test.read(BLOCK),b""):
                    check.update(chunk)
            if digest.digest() != check.digest():
                raise ValueError("Read-back failed. Do not copy the incomplete folder.")
            print("Verified", name, flush=True)
        if remaining or stream.read(1):
            raise ValueError("Source changed. Do not use the incomplete folder.")
        (root/"wbfs").mkdir()
        temp.rename(root/"wbfs"/"RSBE01")
        return root


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso",type=Path)
    parser.add_argument("--output",type=Path,default=Path.home())
    args = parser.parse_args()
    try:
        print("Ready:",stage(args.iso,args.output))
    except (OSError,ValueError) as error:
        parser.exit(1,str(error)+"\n")
