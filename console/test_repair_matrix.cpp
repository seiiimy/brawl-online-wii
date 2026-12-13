// Windows host only. Compile with -lbcrypt. Use run_repair_matrix.py.
#ifdef NDEBUG
#error Assertions are required
#endif
#include <windows.h>
#include <bcrypt.h>
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <io.h>
using Byte=unsigned char;
static Byte reply[1048628];
static BCRYPT_ALG_HANDLE alg;
static int mbedtls_sha256_ret(Byte* bytes,unsigned n,Byte* digest,int) {
    BCRYPT_HASH_HANDLE hash=nullptr;
    if(BCryptCreateHash(alg,&hash,nullptr,0,nullptr,0,0)) return -1;
    int failed=BCryptHashData(hash,bytes,n,0) || BCryptFinishHash(hash,digest,32,0);
    BCryptDestroyHash(hash);
    return failed;
}
static bool matches(const char *path,const Byte *expected) {
    FILE *f=fopen(path,"rb");
    if(!f) return false;
    BCRYPT_HASH_HANDLE hash;
    assert(!BCryptCreateHash(alg,&hash,nullptr,0,nullptr,0,0));
    Byte buf[65536],digest[32];
    while(size_t n=fread(buf,1,sizeof buf,f)) assert(!BCryptHashData(hash,buf,n,0));
    assert(!ferror(f));fclose(f);
    assert(!BCryptFinishHash(hash,digest,32,0));
    BCryptDestroyHash(hash);
    return !memcmp(digest,expected,32);
}
#include "host_menus.h"
#include "repair_pins.h"
static const char *spaceIssue(unsigned,unsigned) { return nullptr; }
static bool syncPart(int fd) { return _commit(fd)==0; }
static unsigned stopAt,nextPart,rejections;
static bool fetchMenuPart(unsigned id,unsigned pos,unsigned n,unsigned attempt) {
    assert(nextPart<sizeof(menuChunks)/sizeof(menuChunks[0]));
    assert(menuChunks[nextPart].id==id && menuChunks[nextPart].part*524288==pos);
    if(nextPart==stopAt && rejections<3) { assert(rejections==attempt); ++rejections;return false; }
    char path[200];
    snprintf(path,sizeof path,"../input/%u.bin",id);
    FILE *f=fopen(path,"rb");assert(f && !fseek(f,pos,SEEK_SET));
    assert(fread(reply+20,1,n,f)==n);fclose(f);
    ++nextPart;
    return true;
}
#include "repair.h"
int main(int argc,char **argv) {
    assert(argc==2 && !BCryptOpenAlgorithmProvider(&alg,BCRYPT_SHA256_ALGORITHM,nullptr,0));
    stopAt=atoi(argv[1]);
    auto core=repair::inspect(false);
    assert(core.missing==4 && core.ready());
    bool failed=false;
    for(int group=0;group<2;++group) {
        if(repair::run(repair::inspect(group))) {
            assert(!failed && rejections==3 && nextPart==stopAt);
            failed=true;
            assert(!repair::run(repair::inspect(group)));
        }
        auto p=repair::inspect(group);
        assert(!p.reason && !p.missing);
    }
    assert(failed && nextPart==38);
    BCryptCloseAlgorithmProvider(alg,0);
}
