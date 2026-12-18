"""Compare Wii and Worker pins offline. Optional full official archives stay local."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ZIP_HASH = {
    "Lite": "1691cc998b1244604e9ff3b0d82ac07111d6e388ffcc618e58d788b7be5012df",
    "Full": "3a2e032d02d5ee729af5286592126a8ef0d21113639f0c9f71e43e5a713992a4",
}
CORE = ["info.pac", "info_training.pac", "sora_menu_main.rel", "mu_menumain.pac"]


def part_pins(entries):
    source=(ROOT/"console/repair_pins.h").read_text(encoding="utf8")
    rows=re.findall(r"\{(\d+),(\d+),\{([0-9,]+)\}\}",source)
    expected=[(i,j) for i,(_,_,size,_) in enumerate(entries.values())
              for j in range((size+524287)//524288)]
    if [(int(i),int(j)) for i,j,_ in rows]!=expected:
        raise ValueError("Missing, duplicated or out-of-order chunk pins")
    pins={(int(i),int(j)):bytes(map(int,raw.split(","))) for i,j,raw in rows}
    if any(len(pin)!=32 for pin in pins.values()):
        raise ValueError("Invalid SHA-256 length")
    return pins


def verify_data(data,name,index,entries,pins):
    _,_,size,digest=entries[name]
    if len(data)!=size or hashlib.sha256(data).hexdigest()!=digest:
        raise ValueError("File mismatch: "+name)
    for j,start in enumerate(range(0,size,524288)):
        if hashlib.sha256(data[start:start+524288]).digest()!=pins[index,j]:
            raise ValueError(f"Chunk mismatch: {name} at {start}")


def catalog():
    cpp = (ROOT / "console/menus.h").read_text(encoding="utf8")
    js = (ROOT / "worker/repair.mjs").read_text(encoding="utf8")
    items = re.findall(r'\{"sd:/([^"]+)","[^"]+",\{([0-9,]+)\},([0-9]+)\}', cpp)
    worker = json.loads(js.split("const assets = ",1)[1].split(";",1)[0])
    if len(items)!=17 or len(worker)!=17 or "coreMenuCount=4;" not in cpp:
        raise ValueError("Review resource count and startup gate")
    if [Path(i[0]).name for i in items[:4]] != CORE:
        raise ValueError("Changed startup file order")
    result = {}
    for (name,pin,size),(offset,compressed,length,digest) in zip(items,worker,strict=True):
        if (name in result or not re.fullmatch(r"Project\+/pf/(info2|menu2|module)/[a-z0-9_]+\.(pac|rel)",name)
                or int(size)!=length or bytes(map(int,pin.split(","))).hex()!=digest
                or len(digest)!=64 or min(offset,compressed,length)<=0 or offset+compressed>1561917280):
            raise ValueError("Catalog mismatch at "+name)
        result[name]=(offset,compressed,length,digest)
    return result


def verify_zip(path,edition,entries):
    pins=part_pins(entries)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=ZIP_HASH[edition]:
            raise ValueError("Wrong official archive for "+edition)
        with zipfile.ZipFile(stream) as z:
            found=set()
            for item in z.infolist():
                name=item.filename.partition("/")[2]
                if name not in entries:
                    continue
                offset,compressed,length,digest=entries[name]
                if name in found or item.file_size!=length:
                    raise ValueError("Wrong or duplicate file: "+name)
                verify_data(z.read(item),name,list(entries).index(name),entries,pins)
                if edition=="Lite":
                    stream.seek(item.header_offset)
                    header=stream.read(30)
                    start=item.header_offset+30+sum(struct.unpack_from("<HH",header,26))
                    if start!=offset or item.compress_size!=compressed or item.compress_type!=zipfile.ZIP_DEFLATED:
                        raise ValueError("Worker range mismatch: "+name)
                found.add(name)
            if found!=entries.keys():
                raise ValueError("Missing files in "+edition)
    print(edition,"archive verified")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lite",type=Path)
    parser.add_argument("--full",type=Path)
    args=parser.parse_args()
    entries=catalog()
    print(len(entries),"matching catalog pins and",len(part_pins(entries)),"chunk entries. Use archives to verify bytes.")
    for edition,path in (("Lite",args.lite),("Full",args.full)):
        if path:
            verify_zip(path,edition,entries)
