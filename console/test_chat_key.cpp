// Host test of chat_key.h: g++ -std=gnu++17 -I. -I<game-code/PPOnline/include> -I<stubs>, run in an empty directory.
// CHAT_STORE: the game's own reader of the file (chat_store.h), so that both sides agree.
#include <cassert>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>
#include <string>
#include "wire.h"
using wire::Byte;
static bool failWrite;
static bool readExact(const char* path,Byte* out,unsigned n) {
    FILE* f=fopen(path,"rb");
    if(!f) return false;
    bool ok=fread(out,1,n,f)==n && fgetc(f)==EOF && !ferror(f);
    fclose(f);
    return ok;
}
static bool writeExact(const char* path,const Byte* data,unsigned n) {
    FILE* f=fopen(path,"wb");
    if(!f) return false;
    bool ok=fwrite(data,1,failWrite?n/2:n,f)==(failWrite?n+1:n);
    return fclose(f)==0 && ok;
}
static uint64_t ticks=123456789;
static uint64_t gettime() { return ticks+=977; }      // a fixed step: two runs at the same clock give the same key
#include "wii/player.h"
#include "chat_key.h"
#ifdef CHAT_STORE
#include "wii/chat_store.h"
#endif
static std::string slurp(const char* p) { std::string s; if(FILE* f=fopen(p,"rb")) { char b[256]; size_t n; while((n=fread(b,1,sizeof b,f))) s.append(b,n); fclose(f); } return s; }
static void put(const char* p,const std::string& s) { FILE* f=fopen(p,"wb"); assert(f && fwrite(s.data(),1,s.size(),f)==s.size()); fclose(f); }
int main() {
    assert(!system("mkdir -p 'sd:/Project+/pf/plugins'"));
    const char *path="sd:/Project+/pf/plugins/bo-chat.bin",*temp="sd:/Project+/pf/plugins/bo-chat.new",*rel="sd:/Project+/pf/plugins/PPOnline.rel";
    wii::PlayerProfile a{},b;
    strcpy(a.uid,"11111111-1111-4111-8111-111111111111"); strcpy(a.key,"a play key of forty characters or so ....");
    b=a; b.key[5]^=1;
    assert(!chatkey::ensure("sd",a) && slurp(path).empty());      // no plugin: nothing to time, no file
    put(rel,std::string(600000,'r'));
    assert(chatkey::ensure("sd",a));
    const std::string one=slurp(path);
    assert(one.size()==72 && chatkey::good((const Byte*)one.data()) && access(temp,F_OK));
    assert(one.substr(4,32)!=one.substr(36,32));
#ifdef CHAT_STORE
    wii::chat::StoredKey k; memcpy(&k,one.data(),72); assert(k.valid());
    k.seed[3]^=1; assert(!k.valid());
#endif
    for(int i=0;i<3;++i) assert(chatkey::ensure("sd",b) && slurp(path)==one);   // never replaced
    for(const std::string& bad:{std::string(),std::string(72,'x'),one.substr(0,71),one+"x",std::string("BWC1")+std::string(68,'\0')}) {
        put(path,bad);
        assert(chatkey::ensure("sd",a) && chatkey::good((const Byte*)slurp(path).data()) && slurp(path)!=one);
    }
    // the same clock: the play key alone makes another identity; the same player at another time too
    remove(path); ticks=1000; assert(chatkey::ensure("sd",a)); const std::string x=slurp(path);
    remove(path); ticks=1000; assert(chatkey::ensure("sd",b)); assert(slurp(path)!=x);
    remove(path); ticks=1001; assert(chatkey::ensure("sd",a)); assert(slurp(path)!=x);
    remove(path); failWrite=true;
    assert(!chatkey::ensure("sd",a) && slurp(path).empty() && access(temp,F_OK));      // a full card: nothing left behind
    failWrite=false;
    assert(chatkey::ensure("sd",a));
    assert(!chatkey::ensure("usb",a));
    puts("PASS: chat key made once, kept, replaced when damaged, quiet on a full card");
}
