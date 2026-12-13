#pragma once
#include "media.h"

// Build a separate Homebrew Channel entry from the user's original Wii
// loader. The source is never modified. No network-supplied path or args.
namespace sdlaunch {
static constexpr char source[]="sd:/apps/project+/loader.dol";
static constexpr char folder[]="sd:/apps/brawl-sd-test";
static constexpr char stage[]="sd:/apps/brawl-wii-check/sd-stage";
static constexpr char metadata[]=
    "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
    "<app version=\"1\"><name>Brawl SD Test</name>"
    "<coder>Brawl Mod Loader contributors</coder>"
    "<short_description>Experimental SD boot for US Brawl</short_description>"
    "<arguments><arg>-codespath=sd:/Project+</arg><arg>-sdmode=1</arg>"
    "<arg>RSBE01</arg></arguments><ahb_access/></app>\n";
static const Byte loaderHash[]={0x2e,0x03,0xaf,0xac,0x0c,0x83,0x28,0x96,
    0x60,0xf6,0xd3,0xc2,0x5b,0xa3,0x2b,0x1f,0xc0,0xc1,0xc8,0x3a,0xad,0xaf,
    0x37,0x8e,0x3b,0x88,0xa1,0x82,0xd7,0x4e,0x9e,0xdd};
static bool entry(const char *dir) {
    char path[128];
    Byte text[sizeof metadata];
    snprintf(path,sizeof path,"%s/meta.xml",dir);
    if(!readExact(path,text,sizeof metadata-1) || memcmp(text,metadata,sizeof metadata-1)) return false;
    snprintf(path,sizeof path,"%s/boot.dol",dir);
    return matches(path,loaderHash);
}
static bool install() {
    if(exists(folder) || !matches(source,loaderHash) || mkdir(stage,0777)) return false;
    FILE *in=fopen(source,"rb");
    if(!in) return false;
    FILE *out=fopen("sd-stage/boot.dol","wb");
    bool ok=out!=nullptr;
    while(ok) {
        size_t n=fread(reply,1,32768,in);
        if(!n) {ok=feof(in) && !ferror(in);break;}
        ok=fwrite(reply,1,n,out)==n;
    }
    fclose(in);
    if(out && fclose(out)) ok=false;
    return ok && writeExact("sd-stage/meta.xml",(const Byte*)metadata,sizeof metadata-1) &&
           entry(stage) && !exists(folder) && !rename(stage,folder) && entry(folder);
}
}
