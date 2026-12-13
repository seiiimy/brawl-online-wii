"""Prepare split WBFS for US Brawl in a fresh local folder."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import struct
import tempfile
import subprocess
import re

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


def check_set(source):
    files = {}
    for part in source.parent.iterdir():
        if part.stem.lower() != source.stem.lower():
            continue
        match = re.fullmatch(r"\.wbf([s1-9])", part.suffix.lower())
        if match:
            suffix = match[1]
            key = 0 if suffix == "s" else int(suffix)
            if key in files:
                raise ValueError("Duplicate parts. Keep one complete matching set together.")
            files[key] = part
    if 0 not in files:
        raise ValueError("Missing the first .wbfs file. Keep every part in the same folder.")
    with files[0].open("rb") as f:
        h = f.read(13)
        if len(h)!=13 or h[:4]!=b"WBFS" or not 9<=h[8]<=16 or not 15<=h[9]<=26 or not h[12]:
            raise ValueError("Invalid WBFS header. Choose the original game file, without renaming it.")
        f.seek(1<<h[8])
        disc = f.read(32)
        if disc[:6]!=b"RSBE01" or disc[24:28]!=MAGIC:
            raise ValueError("This loader needs US Brawl (RSBE01). Check the source game and region.")
    total = 0
    expected = int.from_bytes(h[4:8],"big") << h[8]
    for i in range(max(files)+1):
        if i not in files:
            raise ValueError(f"Missing .wbf{i}. Restore it from the same game copy.")
        size=files[i].stat().st_size
        if not size or size%512 or size>=2**32 or size>files[0].stat().st_size or (i<max(files) and size!=files[0].stat().st_size):
            raise ValueError("Part sizes are incompatible with FAT32. Re-split from your original.")
        total+=size
    if total!=expected:
        raise ValueError("Size mismatch. Check for missing or truncated parts before using this copy.")
    return [files[i] for i in sorted(files)]


def prepare(source, destination):
    source = Path(source).resolve(strict=True)
    destination = Path(destination).resolve(strict=True)
    ext=source.suffix.lower()
    if re.fullmatch(r"\.wbf[s1-9]",ext):
        parts=check_set(source)
        if shutil.disk_usage(destination).free < sum(f.stat().st_size for f in parts)+64*1024**2:
            raise ValueError("Not enough space on the computer for a verified copy.")
        root=Path(tempfile.mkdtemp(prefix="Brawl-SD-",dir=destination))
        temp=root/"incomplete"
        temp.mkdir()
        for i,part in enumerate(parts):
            path=temp/("RSBE01.wbf"+(str(i) if i else "s"))
            with part.open("rb") as src,path.open("xb") as out:
                digest=hashlib.sha256()
                for chunk in iter(lambda:src.read(BLOCK),b""):
                    digest.update(chunk)
                    out.write(chunk)
            with path.open("rb") as test:
                check=hashlib.sha256()
                for chunk in iter(lambda:test.read(BLOCK),b""):
                    check.update(chunk)
            if digest.digest()!=check.digest():
                raise ValueError("Read-back failed. Keep the original.")
        check_set(temp/"RSBE01.wbfs")
        (root/"wbfs").mkdir()
        temp.rename(root/"wbfs"/"RSBE01")
        return root
    if ext in (".zip",".7z",".rar"):
        raise ValueError("Extract the archive on your computer, then select the game inside.")
    if ext not in (".iso",".rvz",".wia",".gcz"):
        raise ValueError("Select your US Brawl ISO, RVZ or WBFS. Avoid renaming other formats.")
    if ext==".iso":
        with source.open("rb") as f:
            header(f.read(256),source.stat().st_size)
    tool=shutil.which("dolphin-tool") or shutil.which("DolphinTool")
    for apps in (Path("/Applications"),Path.home()/"Applications"):
        candidate=apps/"Dolphin.app/Contents/MacOS/dolphin-tool"
        if not tool and candidate.is_file():
            tool=str(candidate)
    if not tool and ext!=".iso":
        raise ValueError("Open Dolphin on your computer. Right-click Brawl, choose Convert File, select ISO, then choose that ISO here. Keep the original.")
    if tool and shutil.disk_usage(destination).free >= 2*SIZE+128*1024**2:
        with tempfile.TemporaryDirectory(dir=destination) as scratch:
            iso=Path(scratch)/"Brawl.iso"
            print("Preparing a smaller copy with Dolphin. Keep the original.",flush=True)
            result=subprocess.run([tool,"convert","-i",str(source),"-o",str(iso),"-f","iso","-s","-u",str(Path(scratch)/"user")])
            if result.returncode or not iso.is_file():
                raise ValueError("Dolphin could not read this game. Use Verify in Dolphin and check your original.")
            return stage(iso,destination,compact=True)
    if ext!=".iso":
        raise ValueError("Free 18 GB on the computer for conversion. No SD space is used yet.")
    return stage(source,destination)


def stage(source, destination, compact=False):
    source = Path(source).resolve(strict=True)
    destination = Path(destination).resolve(strict=True)
    if not source.is_file() or source.suffix.lower() != ".iso":
        raise ValueError("Choose the .iso on the computer.")
    with source.open("rb") as stream:
        meta = header(stream.read(256), os.fstat(stream.fileno()).st_size)
        stream.seek(0)
        if compact:
            zero=bytes(BLOCK)
            used=0
            for i in range((SIZE+BLOCK-1)//BLOCK):
                chunk=stream.read(min(BLOCK,SIZE-i*BLOCK))
                if len(chunk)!=min(BLOCK,SIZE-i*BLOCK):
                    raise ValueError("Incomplete source file.")
                keep=chunk!=zero[:len(chunk)]
                used+=int(keep)
                struct.pack_into(">H",meta,768+2*i,used if keep else 0)
            struct.pack_into(">I",meta,4,(used+1)*BLOCK//512)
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
                        while compact and remaining and not struct.unpack_from(">H",meta,768+2*((SIZE-remaining)//BLOCK))[0]:
                            count=min(BLOCK,remaining)
                            if stream.read(count)!=zero[:count]:
                                raise ValueError("Source changed. Start again.")
                            remaining-=count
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
        if compact and remaining:
            while remaining:
                count=min(BLOCK,remaining)
                if stream.read(count)!=zero[:count]:
                    raise ValueError("Source changed. Start again.")
                remaining-=count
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
        root=prepare(args.iso,args.output)
        parts=check_set(root/"wbfs/RSBE01/RSBE01.wbfs")
        print("Ready:",root)
        print("Space for game: %.2f GB. Leave additional free space." % (sum(f.stat().st_size for f in parts)/1e9))
    except (OSError,ValueError) as error:
        parser.exit(1,str(error)+"\n")
