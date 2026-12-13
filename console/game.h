// Separate release domain for the Project+ Wii 3.2.1 plugin.
static const char *live="sd:/Project+/pf/plugins/PPOnline.rel";
static const char *pending="game.new";
static const char *active="game.bwg";
static const char *backup="prior.bwg";
static bool exists(const char* path) { return access(path,F_OK)==0; }
static bool matches(const char* file,const Byte* expected) {
    FILE* f=fopen(file,"rb");
    if(!f) return false;
    Byte digest[32],chunk[4096];
    mbedtls_sha256_context ctx;
    mbedtls_sha256_init(&ctx);
    bool ok=!mbedtls_sha256_starts_ret(&ctx,0);
    while(ok) {
        auto n=fread(chunk,1,sizeof chunk,f);
        if(!n) break;
        ok=!mbedtls_sha256_update_ret(&ctx,chunk,n);
    }
    ok=ok && feof(f) && !ferror(f) && !mbedtls_sha256_finish_ret(&ctx,digest);
    mbedtls_sha256_free(&ctx);
    fclose(f);
    return ok && !memcmp(digest,expected,32);
}
#include "launcher_pins.h"
static bool compatible() {
    static const Byte boot[]={204,244,43,153,220,45,37,183,177,136,134,195,132,52,65,196,168,254,210,39,36,76,192,226,134,12,205,208,135,77,78,8}, code[]={189,62,207,243,31,110,68,233,77,25,29,216,214,228,234,140,21,115,98,52,240,56,135,43,96,189,247,200,29,191,229,37};
    return !exists("sd:/Project+/NETPLAY.GCT") &&
        !exists("sd:/Project+/pf/plugins/bo-test.bin") &&
        (matches("sd:/apps/project+/boot.dol",boot) || matches("sd:/apps/project+/boot.dol",guard::fixed)) &&
        matches("sd:/Project+/RSBE01.GCT",code);
}
// Only a signed receipt whose payload matches the installed REL proves ownership.
static unsigned receipt(const char* name,bool compare) {
    FILE* f=fopen(name,"rb");
    if(!f) return 0;
    auto size=fread(reply,1,sizeof reply,f);
    bool ok=feof(f) && !ferror(f);
    if(size==sizeof reply) ok=fgetc(f)==EOF && !ferror(f);
    fclose(f);
    if(!ok || size<52 || memcmp(reply,"BWR1",4) ||
       !wire::signedBuild(reply,size-52,0,true)) return 0;
    if(compare && (!readExact(live,reply+84,size-116) ||
       !wire::signedBuild(reply,size-52,0,true))) return 0;
    return wire::load(reply+4);
}
static bool finishGame() {
    if(exists(active)) {
        if(exists(backup) && remove(backup)) return false;
        if(rename(active,backup)) return false;
    }
    return rename(pending,active)==0;
}
static unsigned gameVersion() {
    if(exists(pending)) {
        if(exists(live) && receipt(pending,true)) {
            if(!finishGame()) return ~0u;
        } else {
            if(!exists(live) && exists("prior.bin") && rename("prior.bin",live)) return ~0u;
            if(remove(pending)) return ~0u;
        }
    }
    if(!exists(live)) return exists(active)?~0u:0;
    unsigned v=receipt(active,true);
    return v?v:~0u;
}
static bool installGame(unsigned n,unsigned current) {
    if(!wire::signedBuild(reply,n,current,true) ||
       !writeExact(pending,reply,n+52) || !receipt(pending,false)) return false;
    if(!writeExact("game.tmp",reply+84,n-64) ||
       !readExact("game.tmp",reply+84,n-64) || !wire::signedBuild(reply,n,current,true)) return false;
    if(current) {
        if(exists("prior.bin") && remove("prior.bin")) return false;
        if(rename(live,"prior.bin")) return false;
    } else if(exists(live)) return false;
    if(rename("game.tmp",live) || !receipt(pending,true)) {
        if(exists(live)) rename(live,"bad.bin");
        if(current) rename("prior.bin",live);
        return false;
    }
    return finishGame() && writeExact("game.ver",reply+4,4);
}
