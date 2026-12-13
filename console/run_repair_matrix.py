"""Offline Windows host matrix. Never runs against an SD card."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"worker"))
import verify_catalog as vc


def run(compiler,data):
    entries=vc.catalog()
    pins=vc.part_pins(entries)
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        (root/"input").mkdir()
        for index,name in enumerate(entries):
            raw=data[name]
            vc.verify_data(raw,name,index,entries,pins)
            (root/"input"/f"{index}.bin").write_bytes(raw)
        for name in ("test_repair_matrix.cpp","repair_pins.h","repair.h"):
            shutil.copyfile(HERE/name,root/name)
        header=(HERE/"menus.h").read_text(encoding="utf8")
        for index,name in enumerate(entries):
            header=header.replace('"sd:/'+name+'"',f'"item{index}.dat"')
        if "sd:" in header or header.count('"item')!=len(entries):
            raise ValueError("Failed to isolate host paths")
        (root/"host_menus.h").write_text(header,encoding="utf8")
        exe=root/"matrix.exe"
        subprocess.run([*compiler,"-std=c++17","-Wall","-Werror","test_repair_matrix.cpp","-lbcrypt","-o",str(exe)],cwd=root,check=True)
        for stop in range(len(pins)):
            with tempfile.TemporaryDirectory(dir=root) as case:
                subprocess.run([str(exe),str(stop)],cwd=case,check=True)
                for i,name in enumerate(entries):
                    if (Path(case)/f"item{i}.dat").read_bytes()!=data[name]:
                        raise ValueError(f"Wrong final bytes at {stop}: {name}")
                if list(Path(case).glob("*.bwpart")):
                    raise ValueError("Unexpected partial after recovery")
        print(len(pins),"network interruption points passed. Host only.")


if __name__=="__main__":
    if os.name!="nt":
        raise SystemExit("Windows host with bcrypt required")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lite",type=Path)
    parser.add_argument("--compiler",nargs="+",default=["g++"])
    args=parser.parse_args()
    entries=vc.catalog()
    vc.verify_zip(args.lite,"Lite",entries)
    with zipfile.ZipFile(args.lite) as archive:
        data={item.filename.partition("/")[2]:archive.read(item) for item in archive.infolist()
              if item.filename.partition("/")[2] in entries}
    run(args.compiler,data)
