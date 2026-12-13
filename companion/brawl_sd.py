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


import platform
import urllib.request
import zipfile

TOOLS = {
    "macOS-AppleSilicon": ("9722b4cf9e876488e167f69f6af606453709b425d1ac27090ba26285cbff6eb9",17764230),
    "macOS-Intel": ("4615cf7855e950a9c4bfae06f990e355c30a1362bb998f01d79530c6bc250238",19294837),
    "win-x64": ("0b04a03dcf5cc03cddfa815770ecc7285ba65fa36c519db029cab8582114e6f5",18472683),
}


def converter(work):
    if platform.system()=="Darwin":
        target="macOS-AppleSilicon" if platform.machine()=="arm64" else "macOS-Intel"
        binary="nkit"
    elif platform.system()=="Windows":
        target,binary="win-x64","nkit.exe"
    else:
        raise ValueError("Use the Mac or Windows companion for NKit conversion.")
    pin,size=TOOLS[target]
    cache=Path.home()/".brawl-wii"/"tools"
    cache.mkdir(parents=True,exist_ok=True)
    name=f"NKit_{target}_CLI_3.2.2.zip"
    archive=cache/name
    if not archive.is_file() or archive.stat().st_size!=size or hashlib.sha256(archive.read_bytes()).hexdigest()!=pin:
        print("Getting the verified NKit converter. The game stays on this computer.",flush=True)
        url="https://github.com/Nanook/NKit/releases/download/v3.2.2/"+name
        with urllib.request.urlopen(url,timeout=60) as resp:
            payload=resp.read(size+1)
        if len(payload)!=size or hashlib.sha256(payload).hexdigest()!=pin:
            raise ValueError("NKit download failed verification. Check your connection and retry.")
        with tempfile.NamedTemporaryFile(dir=cache,delete=False) as temp:
            temp.write(payload)
        os.replace(temp.name,archive)
    import io
    payload=archive.read_bytes()
    if hashlib.sha256(payload).hexdigest()!=pin:
        raise ValueError("NKit changed. Retry the download.")
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        exe=work/binary
        with exe.open("xb") as f:
            f.write(z.read(binary))
        exe.chmod(0o700)
        with (work/"nkit.yaml").open("xb") as f:
            f.write(z.read("nkit.yaml"))
    return exe


def file_hash(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(BLOCK),b""):
            h.update(chunk)
    return h.digest()


def split_one(image,folder,generated=False):
    # Only a freshly generated scratch WBFS can be consumed in reverse.
    # User-owned input always stays open read-only.
    with image.open("rb") as f:
        h=f.read(13)
        if len(h)!=13 or h[:4]!=b"WBFS" or not 9<=h[8]<=16 or not 15<=h[9]<=26 or h[12]!=1:
            raise ValueError("Expected a single-disc Wii WBFS.")
        size=int.from_bytes(h[4:8],"big") << h[8]
        if size!=image.stat().st_size or not size or size>PART*10:
            raise ValueError("Unexpected WBFS size. Keep matching parts together.")
        f.seek(1<<h[8])
        disc_header=f.read(256)
        if disc_header[:6]!=b"RSBE01" or disc_header[24:28]!=MAGIC:
            raise ValueError("Choose US Super Smash Bros. Brawl (RSBE01).")
        count=(SIZE+(1<<h[9])-1)>>h[9]
        table=f.read(2*count)
        if len(table)!=2*count:
            raise ValueError("Missing WBFS block table.")
        used=[x for x, in struct.iter_unpack(">H",table) if x]
        if not used or len(set(used))!=len(used) or ((max(used)+1)<<h[9])>size:
            raise ValueError("Invalid WBFS block map. Verify your original game.")
        first=int.from_bytes(table[:2],"big")
        f.seek(first<<h[9])
        if not first or f.read(256)!=disc_header:
            raise ValueError("The WBFS disc header does not match its data.")
        f.seek((first<<h[9])+512)
        if f.read(4)==b"NKIT":
            raise ValueError("NKit data remains. Restore the original ISO with NKit recovery first.")
    if generated and (image.is_symlink() or image.stat().st_nlink!=1 or image.resolve().parent!=folder.parent/"work"/"out"):
        raise ValueError("Unsafe scratch file. Stopped.")
    with image.open("r+b" if generated else "rb") as f:
        for index in reversed(range((size+PART-1)//PART)):
            f.seek(index*PART)
            left=min(PART,size-index*PART)
            dest=folder/("RSBE01.wbf"+(str(index) if index else "s"))
            digest=hashlib.sha256()
            with dest.open("xb") as out:
                while left:
                    chunk=f.read(min(left,BLOCK))
                    if not chunk:
                        raise ValueError("File ended early. Check the original.")
                    out.write(chunk)
                    digest.update(chunk)
                    left-=len(chunk)
                out.flush()
                os.fsync(out.fileno())
            if file_hash(dest)!=digest.digest():
                raise ValueError("Copy verification failed. Keep your original.")
            if generated:
                f.truncate(index*PART)
            print("Verified",dest.name,flush=True)
    check_set(folder/"RSBE01.wbfs")


def prepare_small(source,destination):
    source=Path(source).resolve(strict=True)
    destination=Path(destination).resolve(strict=True)
    ext=source.suffix.lower()
    if not source.is_file() or ext in (".zip",".rar",".7z"):
        raise ValueError("Extract the game first. Select the game file inside, not the archive.")
    if re.fullmatch(r"\.wbf[s1-9]",ext) and source.stat().st_size<2**32:
        return prepare(source,destination)
    if ext not in (".iso",".gcz",".rvz",".wbfs",".wia",".nkit"):
        raise ValueError("Choose the original NKit, ISO, RVZ or WBFS file. Do not change its extension.")
    if ext==".iso":
        with source.open("rb") as f:
            disc=f.read(516)
        if disc[:6]!=b"RSBE01" or disc[24:28]!=MAGIC:
            raise ValueError("This Wii build needs US Brawl, disc ID RSBE01.")
        if disc[512:]!=b"NKIT" and source.stat().st_size!=SIZE:
            raise ValueError("Incomplete ISO. Choose the original full ISO or NKit file.")
    need=source.stat().st_size+64*1024**2 if ext==".wbfs" else SIZE+PART+256*1024**2
    if shutil.disk_usage(destination).free<need:
        raise ValueError("Free 10 GB on this computer first. Keep the original game.")
    with tempfile.TemporaryDirectory(prefix="Brawl-prep-",dir=destination) as scratch:
        scratch=Path(scratch)
        folder=scratch/"parts"
        folder.mkdir()
        if ext==".wbfs":
            split_one(source,folder)
        else:
            work=scratch/"work"
            work.mkdir()
            exe=converter(work)
            output=work/"out"
            output.mkdir()
            print("Making the compact Wii copy. This can take several minutes.",flush=True)
            result=subprocess.run([str(exe),"convert","--no-config","--format","wbfs:n",
                "--output",str(output),"--temp",str(work/"temp"),"--input",str(source)],
                cwd=work,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            files=list(output.glob("*.wbfs"))
            if result.returncode or len(files)!=1:
                raise ValueError("Conversion failed. For NKit, restore the ISO with the matching recovery files or use a complete US disc dump. Your original was kept.")
            split_one(files[0],folder,generated=True)
        root=Path(tempfile.mkdtemp(prefix="Brawl-SD-",dir=destination))
        (root/"wbfs").mkdir()
        folder.rename(root/"wbfs/RSBE01")
        return root


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso",type=Path)
    parser.add_argument("--output",type=Path,default=Path.home())
    parser.add_argument("--small",action="store_true")
    args = parser.parse_args()
    try:
        root=(prepare_small if args.small else prepare)(args.iso,args.output)
        parts=check_set(root/"wbfs/RSBE01/RSBE01.wbfs")
        print("Ready:",root)
        print("Space for game: %.2f GB. Leave additional free space." % (sum(f.stat().st_size for f in parts)/1e9))
    except (OSError,ValueError) as error:
        parser.exit(1,str(error)+"\n")
