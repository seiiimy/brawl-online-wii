"""Run the Wii Check self-update transaction with disposable files and fault injection."""
import argparse
from pathlib import Path
import subprocess
import tempfile

main=Path(__file__).with_name("main.cpp").read_text(encoding="utf8")
src=r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#ifdef _WIN32
#include <io.h>
#define fsync _commit
#endif
using Byte=unsigned char;
constexpr unsigned maxPayload=4*1024*1024;
static unsigned binarySize=256;
static Byte reply[maxPayload+52],key[1]={42};
static unsigned Build=10,mode=0;
namespace ui { bool homebrewWarning=false; void installScreen(){} }
namespace wire {
unsigned load(const Byte *p){return p[3];}
bool valid(const Byte *k,const Byte*,unsigned){return *k==42;}
bool signedBuild(const Byte *b,unsigned n,unsigned current){
    if(n!=binarySize+64 || n>maxPayload || b[7]<=current || b[20]!=1) return false;
    for(unsigned i=84;i<84+binarySize;++i) if(b[i]!=11) return false;
    return true;
}
}
static int swapFile(const char *a,const char *b){
    if(mode==1 && !strcmp(a,"check-11.tmp")) return -1;
    if(mode==7 && !strcmp(a,"bo-meta.tmp")) return -1;
    int r=rename(a,b);
    if(mode==2 && !r && !strcmp(a,"check-11.tmp")){
        FILE *f=fopen(b,"r+b");assert(f);fputc(55,f);fclose(f);
    }
    return r;
}
static int stageWrite(int fd,const void *p,unsigned size){
    return write(fd,p,mode==5?size-1:size);
}
static size_t markerWrite(const void *p,size_t size,size_t count,FILE *f){
    return mode==6?0:fwrite(p,size,count,f);
}
#define fwrite markerWrite
#define write stageWrite
#define rename swapFile
static const char *spaceIssue(unsigned,unsigned){return mode==3?"No space":nullptr;}
""" + main[main.index("static bool readExact"):main.index("static bool transfer(")] + r"""
static void put(const char *p,unsigned v){
    Byte data[256];memset(data,v,sizeof data);
    assert(writeExact(p,data,sizeof data));
}
static void check(const char *path,unsigned v){
    Byte data[256];assert(readExact(path,data,sizeof data));
    for(Byte c:data) assert(c==v);
}
static bool attempt(unsigned fault=0){
    mode=fault;memset(reply,0,sizeof reply);
    reply[7]=11;reply[20]=fault==4?0:1;
    memset(reply+84,11,binarySize);
    return apply(binarySize+64,key);
}
int main(int argc,char** argv){
    if(argc>1){
        binarySize=unsigned(atoi(argv[1]));
        assert(binarySize>=256 && binarySize<=maxPayload-64);
        put("boot.dol",10);
        assert(!attempt(3) && !attempt(5));
        check("boot.dol",10);
        assert(!attempt(2));
        check("boot.dol",10);
        assert(!remove("check-11.tmp"));
        assert(attempt() && !updateIssue);
        check("previous.dol",10);
        assert(readExact("boot.dol",reply+84,binarySize));
        for(unsigned i=0;i<binarySize;++i) assert(reply[84+i]==11);
        return 0;
    }
    put("boot.dol",10);put("previous.dol",9);
    put("icon.png",77);
    assert(homebrew::sync(10));
    check("bo-icon.bak",77);
    assert(homebrew::same("icon.png",homebrew::banner,sizeof homebrew::banner-1));
    assert(homebrew::sync(10));
    assert(!rename("meta.xml","bo-meta.prev") && homebrew::sync(10));
    mode=7;
    assert(!homebrew::sync(11));
    assert(access("meta.xml",F_OK)==0);
    mode=0;
    Byte marker[4]={0,0,0,10};
    assert(writeExact("installed.bin",marker,4));
    assert(!attempt(4) && !attempt(3) && !attempt(5));
    check("boot.dol",10);check("previous.dol",9);
    key[0]=0;assert(!attempt());key[0]=42;
    assert(access("check-11.tmp",F_OK)!=0);
    put("check-11.tmp",7);assert(!attempt());check("check-11.tmp",7);
    assert(!remove("check-11.tmp"));
    put("check-10.bak",6);assert(!attempt());check("check-10.bak",6);
    assert(!remove("check-10.bak"));
    assert(!attempt(1));check("boot.dol",10);check("check-11.tmp",11);
    assert(!attempt(2));check("boot.dol",10);check("previous.dol",9);
    assert(readExact("installed.bin",marker,4) && marker[3]==10);
    assert(!remove("check-11.tmp"));
    assert(attempt() && !updateIssue);
    assert(!ui::homebrewWarning);
    FILE* xml=fopen("meta.xml","rb");assert(xml);
    char text[4096]={};assert(fread(text,1,sizeof text-1,xml)>0);fclose(xml);
    assert(strstr(text,"<version>11</version>"));
    check("boot.dol",11);check("check-10.bak",10);check("previous.dol",9);
    assert(readExact("installed.bin",marker,4) && marker[3]==11);
    assert(!attempt());check("boot.dol",11);
    assert(!remove("installed.bin") && !remove("check-10.bak") && !remove("previous.dol"));
    put("boot.dol",10);
    assert(attempt(6) && updateIssue && strstr(updateIssue,"installed.bin"));
    check("boot.dol",11);check("previous.dol",10);
    mode=0;put("meta.xml",99);assert(!homebrew::sync(12));check("meta.xml",99);
}
"""
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--compiler",nargs="+",default=["g++"])
args=parser.parse_args()
with tempfile.TemporaryDirectory() as d:
    host=Path(d)/"recovery.cpp"
    exe=Path(d)/"recovery.exe"
    host.write_text(src,encoding="utf8")
    subprocess.run([*args.compiler,"-std=c++17","-Wall","-Werror","-I",str(Path(__file__).resolve().parent),str(host),"-o",str(exe)],check=True,cwd=d)
    subprocess.run([str(exe)],check=True,cwd=d)
    for size in (1048576-64,1048576-63,1514080,4*1024*1024-64):
        with tempfile.TemporaryDirectory() as card:
            subprocess.run([str(exe),str(size)],check=True,cwd=card)
print("Checker self-update and rollback passed with simulated verification.")
