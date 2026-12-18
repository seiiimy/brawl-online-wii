// Run in a fresh disposable directory only.
#ifdef NDEBUG
#error Host tests require assertions
#endif
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
using Byte=unsigned char;
static Byte reply[1048628];
static const struct {const char* path; Byte digest[1]; unsigned size;const char* label;} menuAssets[]={
 {"small.pac",{42},100,"Small"},{"large.pac",{43},524290,"Large"},
 {"bonus.pac",{44},100,"Bonus"}
};
static constexpr unsigned coreMenuCount=2,totalMenuCount=3;
static bool matches(const char *path,const Byte *digest) {
    FILE *f=fopen(path,"rb");
    if(!f) return false;
    int c; unsigned count=0;
    while((c=fgetc(f))!=EOF) { if(c!=*digest) {fclose(f);return false;} ++count; }
    fclose(f);
    return count==(*digest==43?524290u:100u);
}
static const char *checkMenus() {
    for(unsigned i=0;i<coreMenuCount;++i) if(!matches(menuAssets[i].path,menuAssets[i].digest)) return menuAssets[i].path;
    return nullptr;
}
static int mode=0,calls=0;
static bool room=true;
static const char *spaceIssue(unsigned,unsigned) { return room?nullptr:"No room"; }
static bool syncPart(int) { return mode!=4; }
static bool validPart(unsigned id,unsigned,unsigned len) {
    for(unsigned j=0;j<len;++j) if(reply[20+j]!=42+id) return false;
    return true;
}
static bool fetchMenuPart(unsigned id,unsigned pos,unsigned len,unsigned attempt) {
    ++calls;
    if(mode==7 && pos) room=false;
    if(mode==1 && pos) return false;
    if(mode==3 && attempt<2) return false;
    if(mode==5 && pos) {
        FILE *f=fopen("large.pac.bwpart","r+b");assert(f);fputc(99,f);fclose(f);
    }
    if(mode==6) {
        FILE *f=fopen("large.pac","wb");assert(f);fputs("custom",f);fclose(f);
    }
    memset(reply+20,mode==2?0:42+id,len);
    return true;
}
#include "repair.h"
static bool applyPlan(bool extra=false) { return !repair::run(repair::inspect(extra)); }
int main() {
    for(auto &asset:menuAssets) {
        char tmp[160];
        assert(repair::absent(asset.path) && repair::stagePath(asset.path,tmp) && repair::absent(tmp));
    }
    char tmp[160];
    assert(!repair::stagePath("absent-directory/menu.pac",tmp));
    room=false;
    assert(!applyPlan() && calls==0 && repair::absent("small.pac"));
    room=true;
    FILE *blocked=fopen("large.pac.bwpart","wb"); assert(blocked); fclose(blocked);
    assert(!applyPlan() && repair::absent("small.pac"));
    assert(remove("large.pac.bwpart")==0);
    mode=2;
    assert(!applyPlan() && calls==3 && repair::absent("small.pac.bwpart"));
    mode=1;calls=0;
    assert(!applyPlan() && calls==5 && repair::absent("large.pac"));
    assert(matches("small.pac",menuAssets[0].digest));
    auto resume=repair::inspect(false);
    assert(resume.ready() && resume.bytes==2 && resume.offset[1]==524288);
    mode=3;calls=0;
    assert(!repair::run(resume) && calls==3 && !checkMenus() && !applyPlan());
    auto plan=repair::inspect(true);
    assert(plan.ready() && plan.bytes==100 && repair::absent("bonus.pac"));
    assert(applyPlan(true) && !applyPlan(true));
    assert(remove("bonus.pac")==0);
    FILE *extra=fopen("bonus.pac","wb");assert(extra);fputs("custom",extra);fclose(extra);
    assert(repair::inspect(true).blocked && !applyPlan(true) && !checkMenus());
    assert(remove("large.pac")==0);
    auto approved=repair::inspect(false);
    assert(remove("small.pac")==0);
    assert(repair::run(approved) && repair::absent("small.pac"));
    mode=4;
    assert(!applyPlan() && repair::absent("small.pac"));
    assert(matches("small.pac.bwpart",menuAssets[0].digest));
    mode=1;calls=0;
    assert(!applyPlan() && calls==4 && matches("small.pac",menuAssets[0].digest));
    mode=7;
    assert(!applyPlan() && !room && repair::absent("large.pac"));
    room=true;
    auto remaining=repair::inspect(false);
    assert(remaining.ready() && remaining.bytes==2 && remaining.offset[1]==repair::chunk);
    mode=5;
    assert(!applyPlan() && !repair::inspect(false).ready());
    FILE *f=fopen("large.pac.bwpart","rb");assert(f && fgetc(f)==99);fclose(f);
    assert(remove("large.pac.bwpart")==0);
    mode=6;
    assert(!applyPlan());
    f=fopen("large.pac","rb");assert(f && fgetc(f)=='c');fclose(f);
    assert(!applyPlan() && !repair::inspect(false).ready());
}
