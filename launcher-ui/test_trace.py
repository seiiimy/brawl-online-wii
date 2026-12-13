"""Host-only test of the launcher's queue and Wii Check's offline retry."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--compiler",nargs="+",default=["g++"])
args=parser.parse_args()
root=Path(__file__).resolve().parent
common=r"""
#include <cassert>
#include <cstdio>
#include <cstdint>
#ifdef _WIN32
#include <io.h>
#define fsync _commit
#endif
#define PLAY_LOG_ROOT ""
"""
launcher=common+r"""
#define PLAY_TRACE_HOST
uint64_t gettime(){static uint64_t clock=0;return ++clock;}
#include "TraceHooks.h"
extern "C" FILE* __real_fopen(const char* name,const char* mode){return fopen(name,mode);}
extern "C" int __real_fclose(FILE* f){return fclose(f);}
extern "C" size_t __real_fread(void* p,size_t s,size_t n,FILE* f){return fread(p,s,n,f);}
void launch(){
    using namespace playtrace;
    onMenu();onPlay();leaving();
    assert(!last);
    assert(writeBytes(consent,"PT01",4));
    start(Menu,0x0a0d1a0a0a0d1a0aULL);
    Record binary;
    assert(readRecord(current,binary)==1 && !memcmp(binary.nonce,&session,8));
    assert(!remove(current));
    visited=false;
    onMenu();assert(last==Menu);
    onPlay();leaving();assert(last==LeavingMenu);
    assert(!__wrap_fopen("loader.dol","rb") && last==OpenFailed);
    assert(writeBytes("loader.dol","demo",4));
    onPlay();leaving();
    FILE* f=__wrap_fopen("loader.dol","rb");
    assert(f && last==OpeningLoader);
    char buf[4];
    assert(__wrap_fread(buf,1,4,f)==4 && last==ReadData);
    assert(!__wrap_fclose(f));
    onPlay();leaving();
    f=__wrap_fopen("loader.dol","rb");
    char incomplete[8];
    assert(f && __wrap_fread(incomplete,1,sizeof incomplete,f)==4);
    assert(last==ReadFailed && !__wrap_fclose(f));
    for(int i=3;i<8;i++){onPlay();assert(last==Play);}
    onPlay();assert(!last);
}
"""
checker=common+r"""
using Byte=unsigned char;
Byte reply[52]={};
namespace wire {
void store(Byte* p,unsigned v){p[3]=v;}
unsigned load(Byte* p){return p[3];}
}
namespace direct {
int calls=0;
bool request(Byte* m){
    ++calls;
    assert(m[0]=='B' && m[1]=='P' && m[2]=='T' && m[3]=='1');
    assert(m[7]==1 && m[19]==(calls<=3?5:calls==4?6:calls==5?7:2));
    for(int i=20;i<32;i++)assert(!m[i]);
    reply[7]=calls==2?0:m[19];
    return calls!=1;
}
}
namespace ui {char report[96];void draw(const char*){}}
#include "play_trace.h"
void launch();
int main(){
    using namespace playtrace;
    assert(!enabled());
    upload();assert(!direct::calls);
    launch();
    assert(enabled());
    upload();assert(direct::calls==1);
    upload();assert(direct::calls==2);
    upload();assert(direct::calls==10);
    upload();assert(direct::calls==10);
    assert(writeBytes("play0.trc","bad",3));
    assert(toggle() && !enabled());
    assert(!writeBytes("play0.trc","x",1));
    assert(toggle() && enabled());
    upload();assert(direct::calls==10);
    assert(toggle() && !enabled());
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    (d/"launcher.cpp").write_text(launcher,encoding="utf8")
    (d/"checker.cpp").write_text(checker,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-Wall","-Werror","-I",str(root),
        "-I",str(root.parent/"console"),"launcher.cpp","checker.cpp","-o","trace.exe"],cwd=d,check=True)
    subprocess.run([str(d/"trace.exe")],cwd=d,check=True)
print("Consent, loader stages, bounded queue, acknowledgement and offline retry passed")
