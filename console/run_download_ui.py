"""Exercise the framebuffer and the response body reader with simulated transport."""
import argparse
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).parent
direct = (root / "direct.h").read_text(encoding="utf8")
body = direct[direct.index("    if(len>wire::Max)"):direct.index("    stage=0;")]
main = (root / "main.cpp").read_text(encoding="utf8")
transfer = main[main.index("static bool transfer("):main.index('#include "game.h"')]
source = r"""
#include <cassert>
#include <cstdio>
#include <cstring>
using Byte=unsigned char;
constexpr unsigned Build=10;
unsigned draws=0, transferred=0, failAt=0;
static void DCFlushRange(void*,int){++draws;}
#include "ui.h"
namespace wire {
constexpr unsigned Max=131072;
bool valid(Byte*,Byte*,unsigned n){return n+12==transferred;}
}
Byte reply[wire::Max+52],channel[32];
int stream;
int br_sslio_read_all(int*,Byte* dst,unsigned n){
    assert(dst==reply+20+transferred && n<=32768);
    if(failAt && transferred>=failAt) return -1;
    transferred+=n;
    return 0;
}
bool receiveBody(unsigned len,const char *msg="BWU1"){
    transferred=draws=0;
""" + body + r"""
    return true;
}
unsigned gettime(){return 0;}
unsigned ticks_to_millisecs(unsigned t){return t;}
int net_write(int,Byte*,unsigned){assert(false);return -1;}
int net_read(int,Byte*,unsigned n){
    assert(n<=32768);
    if(failAt && transferred>=failAt) return -1;
    transferred+=n;
    return n;
}
""" + transfer + r"""
int main(){
    static unsigned frame[640*480/2];
    ui::target=frame; ui::stride=640; ui::height=480;
    ui::note(false,"Online");
    assert(receiveBody(0) && !draws);
    assert(!receiveBody(wire::Max+1) && !transferred);
    assert(receiveBody(32768) && transferred==32800 && draws==2);
    assert(receiveBody(wire::Max,"BWG1") && draws>1 && draws<=11);
    assert(receiveBody(1024,"BWM1") && !draws);
    failAt=32768;
    assert(!receiveBody(80000) && transferred==32768 && ui::percent==-1);
    transferred=draws=0;
    assert(!transfer(1,reply,80000,false,true) && draws==1 && ui::percent==-1);
    transferred=draws=failAt=0;
    assert(transfer(1,reply,80000,false,true) && transferred==80000 && draws==3);
    ui::allowDetails=ui::details=true;
    ui::draw("Auto",true);
    assert(ui::gray[365][200]!=220);
}
"""
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--compiler",nargs="+",default=["g++"])
args = parser.parse_args()
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d/"build").mkdir()
    (d/"build/ui_data.h").write_text(
        "unsigned char glyphs[190][751]={},pixels[96*96*4]={};",encoding="utf8")
    (d/"ui.h").write_bytes((root/"ui.h").read_bytes())
    (d/"download.cpp").write_text(source,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-Wall","-Werror","download.cpp",
                    "-o","download.exe"],check=True,cwd=d)
    subprocess.run([str(d/"download.exe")],check=True,cwd=d)
print("Download and framebuffer tests passed with simulated I/O.")
