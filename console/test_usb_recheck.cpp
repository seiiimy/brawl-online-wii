// Run in an empty temporary directory.
#include <cassert>
#include "media.h"
int main(){
    unsigned char buf[32768]={};
    memcpy(buf,"WBFS",4);
    buf[7]=128; buf[8]=9; buf[9]=15; buf[12]=1;
    memcpy(buf+512,"RSBE01",6);
    memcpy(buf+536,"\x5d\x1c\x9e\xa3",4);
    auto writePart=[&](const char *path) {
        FILE *f=fopen(path,"wb");
        assert(f && fwrite(buf,1,sizeof buf,f)==sizeof buf);
        assert(!fclose(f));
    };
    writePart("RSBE01.wbfs");
    writePart("RSBE01.wbf1");
    media::Scan info;
    int budget=512;
    media::scan(".",budget,info);
    assert(info.stillReadable());
    assert(!remove("RSBE01.wbf1"));
    assert(!info.stillReadable());
    writePart("RSBE01.wbf1");
    buf[512]='X';
    writePart("RSBE01.wbfs");
    assert(!info.stillReadable());
    puts("PASS: split WBFS, lost part and changed ID");
}
