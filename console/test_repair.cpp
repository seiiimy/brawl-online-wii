// Run in a fresh disposable directory only.
#ifdef NDEBUG
#error Host tests require assertions
#endif
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
using Byte=unsigned char;
static Byte reply[524308];
static const struct {const char* path; Byte digest[1]; unsigned size;} menuAssets[]={
 {"small.pac",{42},100},{"large.pac",{43},524290}
};
static bool matches(const char *path,const Byte *digest) {
    FILE *f=fopen(path,"rb");
    if(!f) return false;
    int c; unsigned count=0;
    while((c=fgetc(f))!=EOF) { if(c!=*digest) {fclose(f);return false;} ++count; }
    fclose(f);
    return count==(*digest==42?100u:524290u);
}
static const char *checkMenus() {
    for(auto &f:menuAssets) if(!matches(f.path,f.digest)) return f.path;
    return nullptr;
}
static int mode=0;
static bool fetchMenuPart(unsigned id,unsigned pos,unsigned len) {
    if(mode==1 && pos) return false;
    memset(reply+20,mode==2?0:42+id,len);
    return true;
}
#include "repair.h"
int main() {
    assert(repair::absent("small.pac") && repair::absent("large.pac"));
    assert(repair::absent("small.pac.bwpart") && repair::absent("large.pac.bwpart"));
    char tmp[160];
    assert(!repair::stagePath("absent-directory/menu.pac",tmp));
    FILE *blocked=fopen("large.pac.bwpart","wb"); assert(blocked); fclose(blocked);
    assert(!repair::eligible() && !repair::run() && repair::absent("small.pac"));
    assert(remove("large.pac.bwpart")==0);
    mode=2;
    assert(!repair::run() && repair::absent("small.pac"));
    mode=1;
    assert(!repair::run() && repair::absent("large.pac") && repair::absent("large.pac.bwpart"));
    assert(matches("small.pac",menuAssets[0].digest));
    mode=0;
    assert(repair::run() && !checkMenus() && !repair::eligible());
    assert(remove("large.pac")==0);
    FILE *f=fopen("large.pac.bwpart","wb"); assert(f); fclose(f);
    assert(!repair::run() && !repair::absent("large.pac.bwpart"));
    assert(remove("small.pac")==0);
    f=fopen("small.pac","wb"); assert(f); fputs("custom",f); fclose(f);
    assert(!repair::eligible() && !repair::run());
    f=fopen("small.pac","rb"); assert(f && fgetc(f)=='c'); fclose(f);
}
