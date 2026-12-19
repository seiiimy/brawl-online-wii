"""Exercise the real plugin transaction and launcher recovery on disposable host files."""
import argparse
from pathlib import Path
import subprocess
import tempfile

root=Path(__file__).parent
game=(root/"game.h").read_text(encoding="utf8")
guard=(root/"guard.h").read_text(encoding="utf8")
main=(root/"main.cpp").read_text(encoding="utf8")
src=r"""
#include <stdio.h>
#include <string.h>
#include <errno.h>
#include <sys/stat.h>
#include <assert.h>
#include <unistd.h>
#include <fcntl.h>
#ifdef _WIN32
#include <io.h>
#define fsync _commit
#endif
using Byte=unsigned char;
constexpr unsigned limit=4*1024*1024;
unsigned payloadSize=256;
Byte reply[limit+52];
const char *live="live", *active="game.bwg", *pending="game.new", *backup="prior.bwg";
bool exists(const char *p){struct stat s;return stat(p,&s)==0;}
namespace wire {
unsigned load(const Byte* b){return b[0];}
// Synthetic signature oracle. Only the exact fixture payload for this version passes.
bool signedBuild(const Byte* b,unsigned n,unsigned current,bool game){
    if(!game || n!=payloadSize+64 || n>limit || b[4]<=current || b[4]>5 || b[20]!=42) return false;
    for(unsigned i=0;i<payloadSize;++i) if(b[84+i]!=b[4]) return false;
    return true;
}
}
""" + main[main.index("static bool readExact"):main.index("static const char *spaceIssue(")] + game[game.index("static unsigned receipt("):] + r"""
void payload(unsigned v){
    memset(reply,0,sizeof reply);
    memcpy(reply,"BWR1",4);
    reply[4]=v;reply[20]=42;
    memset(reply+84,v,payloadSize);
}
void record(const char* path,unsigned v){
    payload(v);assert(writeExact(path,reply,372));
}
void file(const char* path,unsigned v){
    payload(v);assert(writeExact(path,reply+84,256));
}
bool same(const char* path,unsigned v){
    Byte b[256];payload(v);
    return readExact(path,b,256) && !memcmp(b,reply+84,256);
}
namespace guard {
const char *app="boot.dol",*backup="stock321.dol";
unsigned original=1,fixed=2;
bool matches(const char* p,unsigned v){return same(p,v);}
""" + guard[guard.index("static bool absent"):guard.index("static bool stock")] + guard[guard.index("static bool recover"):guard.index("static bool decode")] + r"""
}
using guard::matches;
namespace sdlaunch {const char *source="loader.dol";unsigned loaderHash=3;}
bool noSpace=false;
const char *spaceIssue(unsigned,unsigned){return noSpace?"Full":nullptr;}
bool syncPart(int fd){return fsync(fd)==0;}
""" + (root/"play_check.h").read_text(encoding="utf8").replace("#pragma once","").replace("sd:/apps/brawl-sd-test/boot.dol","spare.dol") + r"""
int main(int argc,char**){
    if(argc>1) {
        payloadSize=limit-64;
        payload(1);
        assert(installGame(limit,0) && gameVersion()==1);
        payload(2);
        assert(installGame(limit,1) && gameVersion()==2);
        assert(readExact(live,reply,payloadSize));
        for(unsigned i=0;i<payloadSize;++i) assert(reply[i]==2);
        assert(readExact("prior.bin",reply,payloadSize));
        for(unsigned i=0;i<payloadSize;++i) assert(reply[i]==1);
        return 0;
    }
    assert(gameVersion()==0);
    payload(1);assert(installGame(320,0) && gameVersion()==1);
    record(pending,2);assert(gameVersion()==1 && !exists(pending));
    record(pending,2);assert(!rename(live,"prior.bin"));
    file("prior.bin",9);
    assert(gameVersion()==~0u && !exists(live) && exists(pending) && same("prior.bin",9));
    file("prior.bin",1);
    record(active,2);assert(gameVersion()==~0u && !exists(live));
    record(active,1);assert(gameVersion()==1 && gameVersion()==1 && same(live,1));
    record(pending,2);file(live,9);
    assert(gameVersion()==~0u && exists(pending) && same(live,9));
    file(live,2);assert(!rename(active,backup));
    assert(gameVersion()==2 && !exists(pending));
    file("prior.bin",9);payload(3);
    assert(!installGame(320,2) && same("prior.bin",9) && gameVersion()==2);
    file("prior.bin",1);payload(3);
    assert(installGame(320,2) && gameVersion()==3 && same("prior.bin",2));
    file(live,9);payload(4);
    assert(!installGame(320,3) && same(live,9) && same("prior.bin",2));
    file(guard::backup,9);
    assert(!guard::recover() && !exists(guard::app));
    file(guard::backup,1);file(guard::app,9);
    assert(!guard::recover() && same(guard::app,9));
    assert(!remove(guard::app) && guard::recover() && same(guard::app,1));
    assert(!guard::recover());
    using namespace playcheck;
    assert(inspect().issue && inspect().action==None);
    file(spare,3);
    assert(inspect().action==RestoreLoader);
    file(sdlaunch::source,9);
    assert(!restore(RestoreLoader) && same(sdlaunch::source,9));
    assert(!remove(sdlaunch::source));
    noSpace=true;
    assert(!restore(RestoreLoader) && !exists(sdlaunch::source));
    noSpace=false;
    file(staging,9);
    assert(!restore(RestoreLoader) && same(staging,9));
    assert(!remove(staging));
    assert(restore(RestoreLoader) && same(sdlaunch::source,3) && same(spare,3));
    assert(!inspect().issue && inspect().action==None);
    file(guard::app,2); file(guard::backup,9);
    assert(!restore(RestoreOriginal) && same(guard::app,2));
    file(guard::backup,1);
    assert(inspect().action==RestoreOriginal);
    file(archived,9);
    assert(!restore(RestoreOriginal) && same(archived,9));
    assert(!remove(archived));
    file(guard::app,9);
    assert(!restore(RestoreOriginal) && same(guard::app,9));
    file(guard::app,2);
    assert(restore(RestoreOriginal) && same(guard::app,1) && same(archived,2));
    assert(!restore(RestoreOriginal));
}
"""
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--compiler",nargs="+",default=["g++"])
args=parser.parse_args()
with tempfile.TemporaryDirectory() as d:
    host=Path(d)/"recovery.cpp"
    exe=Path(d)/"recovery.exe"
    host.write_text(src,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-Wall","-Werror",str(host),"-o",str(exe)],check=True,cwd=d)
    subprocess.run([str(exe)],check=True,cwd=d)
    with tempfile.TemporaryDirectory() as card:
        subprocess.run([str(exe),"max"],check=True,cwd=card)
print("Plugin transaction and launcher recovery passed with simulated verification.")
