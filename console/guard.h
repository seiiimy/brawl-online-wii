#include <fcntl.h>
#pragma once
// All paths and digests are fixed in the signed checker. The network can
// supply only the one pinned delta. Never interpret unverified data.
namespace guard {
static constexpr char app[]="sd:/apps/project+/boot.dol";
static constexpr char elf[]="sd:/apps/project+/boot.elf";
static constexpr char backup[]="sd:/apps/brawl-wii-check/stock321.dol";
static constexpr char temp[]="sd:/apps/brawl-wii-check/guard321.tmp";
static constexpr unsigned baseSize=1749372, outputSize=1312384, deltaSize=412068;
static bool absent(const char* path) {
    struct stat st;
    return stat(path,&st)!=0 && errno==ENOENT;
}
static bool stock() {
    return matches(app,original) && matches(elf,elfHash) &&
        matches(sdlaunch::source,sdlaunch::loaderHash) &&
        matches("sd:/apps/project+/textures.tpl",texture);
}
static bool recover() {
    if(!absent(app) || !matches(backup,original)) return false;
    return !rename(backup,app) && matches(app,original);
}
static bool decode(const Byte* src,unsigned size,const Byte* delta,unsigned n,FILE* f) {
    unsigned made=0;
    while(n>=4) {
        unsigned count=wire::load(delta);
        delta+=4;n-=4;
        if(count>n || count>outputSize-made || fwrite(delta,1,count,f)!=count) return false;
        delta+=count;n-=count;made+=count;
        if(!n) return made==outputSize;
        if(n<8) return false;
        unsigned offset=wire::load(delta),len=wire::load(delta+4);
        delta+=8;n-=8;
        if(!len || offset>size || len>size-offset || len>outputSize-made ||
            fwrite(src+offset,1,len,f)!=len) return false;
        made+=len;
    }
    return false;
}
static bool stage(const Byte *patch,unsigned n) {
    Byte hash[32];
    if(n!=deltaSize || mbedtls_sha256_ret(patch,n,hash,0) || memcmp(hash,patchHash,32)) return false;
    Byte* src=(Byte*)malloc(baseSize);
    if(!src) return false;
    bool ok=readExact(elf,src,baseSize);
    int fd=ok?open(temp,O_WRONLY|O_CREAT|O_EXCL,0600):-1;
    FILE* f=fd<0?nullptr:fdopen(fd,"wb");
    if(!f && fd>=0) close(fd);
    ok=f && decode(src,baseSize,patch,n,f) && !fflush(f) && syncPart(fd);
    free(src);
    if(f && fclose(f)) ok=false;
    return ok && matches(temp,fixed);
}
static bool install() {
    if(!stock() || !absent(backup) || spaceIssue(outputSize,3)) return false;
    if(absent(temp)) {
        Byte msg[64]={};
        memcpy(msg,"BWL2",4);
        wire::store(msg+4,1);
        uint64_t t=gettime();
        memcpy(msg+8,&t,8);
        if(!direct::request(msg) || wire::load(reply+4)!=1 ||
           !stage(reply+20,wire::load(reply+16))) return false;
    }
    if(!matches(temp,fixed) || !stock() || !absent(backup) || rename(app,backup)) return false;
    if(!matches(backup,original) || !absent(app) || rename(temp,app)) {
        recover();
        return false;
    }
    if(matches(app,fixed)) return true;
    if(absent(temp) && !rename(app,temp)) recover();
    return false;
}
}
