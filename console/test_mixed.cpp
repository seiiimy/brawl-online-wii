#include <cassert>
#include <cstdio>
#include <cstring>
#include "media.h"

// Run in an empty disposable directory with an empty games/ folder.
int main() {
    const char *path="games/game.iso";
    auto check=[](bool partial) {
        int budget=512;
        media::Scan info;
        media::scan(".",budget,info);
        assert(!info.copies && info.partial==partial && !info.limited);
    };
    auto put=[&](const char *path,unsigned char *data,unsigned n) {
        FILE *f=fopen(path,"wb");
        assert(f && fwrite(data,1,n,f)==n && !fclose(f));
    };
    unsigned char h[32]={};
    memcpy(h+28,"\xc2\x33\x9f\x3d",4);
    put(path,h,32);
    check(false);
    put("games/bad.iso",h,12);
    check(true);
    put("games/bad.iso",h,32);
    check(false);
    put("games/bad.wbfs",h,32);
    check(true);
    memset(h,0,32);
    put(path,h,32);
    assert(media::image(path,false)==media::Unknown);
    puts("PASS: GameCube excluded, malformed ISO, short read and bad WBFS still flagged");
}
