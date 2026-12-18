"""Exercise the Wii shortcut installer under a temporary, isolated POSIX root."""
from pathlib import Path
import hashlib
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

root = Path(__file__).resolve().parent
src = (root/"main.cpp").read_text()
header = (root/"sd_launch.h").read_text()
loader = Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else bytes(range(256))*9623
if len(sys.argv)>1:
    pin = header.split("loaderHash[]={")[1].split("};")[0]
    assert hashlib.sha256(loader).digest()==bytes(int(x,16) for x in pin.split(","))
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    code = """
#include <unistd.h>
#include <cstdio>
#include <cstring>
#include <sys/stat.h>
#include <cassert>
using Byte=unsigned char;
static Byte reply[32768];
bool exists(const char* name) {return access(name,F_OK)==0;}
bool matches(const char* name,const Byte*) {
    FILE *a=fopen(name,"rb"),*b=fopen("reference","rb");
    if(!a || !b) return false;
    int x,y;
    do { x=fgetc(a); y=fgetc(b); } while(x==y && x!=EOF);
    fclose(a);fclose(b);
    return x==y;
}
"""+src[src.index("static bool readExact"):src.index("static const char *spaceIssue")]+"""
#include "sd_launch.h"
int main(int argc,char** argv) {
    bool usb=argv[1][0]=='u';
    return sdlaunch::install(usb)?0:1;
}
"""
    (d/"test.cpp").write_text(code)
    subprocess.run(["g++","-std=c++17","-I",root,"test.cpp","-o","install"],cwd=d,check=True)
    for media in ("usb","sd"):
        for case in ("normal","custom","partial","changed","missing"):
            base=d/(media+case)
            apps=base/"sd:/apps"
            check=apps/"brawl-wii-check"
            check.mkdir(parents=True)
            source=apps/"project+/loader.dol"
            source.parent.mkdir()
            (base/"reference").write_bytes(loader)
            if case!="missing": source.write_bytes(loader if case!="changed" else loader[:-1])
            dest=apps/("brawl-usb-play" if media=="usb" else "brawl-sd-test")
            stage=check/("usb-play-stage" if media=="usb" else "sd-stage")
            if case in ("custom","partial"):
                folder=dest if case=="custom" else stage
                folder.mkdir()
                (folder/"boot.dol").write_bytes(b"preserve")
            def snapshot():
                return {p.relative_to(base):hashlib.sha256(p.read_bytes()).digest()
                        for p in base.rglob("*") if p.is_file()}
            def install():
                return subprocess.run([d/"install",media],cwd=base).returncode
            before=snapshot()
            if case=="normal":
                assert install()==0
                assert (dest/"boot.dol").read_bytes()==loader
                args=[a.text for a in ElementTree.parse(dest/"meta.xml").findall("arguments/arg")]
                expected=["RSBE01","-codespath=sd:/Project+"] if media=="usb" else [
                    "-codespath=sd:/Project+","-sdmode=1","RSBE01"]
                assert args==expected and not stage.exists()
                assert before.items()<=snapshot().items()
                before=snapshot()
            assert install()==1 and before==snapshot()
print("PASS both shortcuts, XML arguments, verified copy, repeated install and preservation")
