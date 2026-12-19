#pragma once
// Private developer app only. Nothing in the normal Play, update or game
// receipt paths selects this mod directory. Keep the original signed game
// and all original plugins in place, including the account profile.
#if !defined(BO_MEDIA_LAB) || !defined(START_TEST)
#error Preview requires the standalone, non-updating media lab
#endif

namespace preview {
#include "bo_preview_data.h"
struct Sibling {
    const char *name;
    unsigned size;
    Byte hash[32];
};
static const Sibling others[]={
    {"AsyncRSP.rel",7080,{
        0x45,0x66,0xd5,0x72,0x08,0xbb,0x01,0x0a,0x95,0x95,0xe0,0x07,0x86,0x49,0xfd,0xf1,
        0x6f,0xd5,0xe9,0x48,0xef,0x3e,0xc6,0xdd,0x05,0xa8,0xfc,0x3b,0xfc,0x47,0xee,0xef}},
    {"lavaInjectLoader.rel",2272,{
        0x01,0x6c,0x56,0xff,0x9b,0x51,0x53,0xc4,0x33,0xdd,0xcb,0xa7,0xab,0xad,0xcf,0xe2,
        0xeb,0x79,0x3d,0xd3,0x26,0x21,0x37,0x14,0xa7,0xeb,0x0d,0xd5,0x81,0x9b,0xd6,0x1c}},
    {"lavaNeutralSpawns.rel",2240,{
        0xcd,0x21,0x58,0x0a,0x3c,0x99,0xe9,0x66,0xf0,0xa3,0x25,0x3f,0x3a,0x9e,0xcd,0xb6,
        0xc1,0x79,0x27,0x0e,0x49,0x7c,0x8d,0xb2,0x01,0x9a,0xa6,0x20,0x4d,0x93,0x6b,0x42}}
};
static bool known(const char *name) {
    for(auto& item:others) if(!strcasecmp(item.name,name)) return true;
    return !strcasecmp(name,"PPOnline.rel") || !strcmp(name,".") || !strcmp(name,"..");
}
static bool stage(const char *directory,const char *name,const Byte *data,unsigned size,
                  const Byte *sha) {
    char path[128],tmp[128];
    snprintf(path,sizeof path,"%s/%s",directory,name);
    if(!homebrew::missing(path)) return matches(path,sha);
    snprintf(tmp,sizeof tmp,"%s/.pending",directory);
    if(!homebrew::missing(tmp) || !writeExact(tmp,data,size) || !matches(tmp,sha)) return false;
    return homebrew::missing(path) && !rename(tmp,path) && matches(path,sha);
}
static const char *prepare(const Plan& p,int width) {
    static const Byte common2[]={
        0xd4,0x3d,0x20,0x79,0x62,0x59,0x2e,0xb9,0x14,0x62,0x9d,0x0b,0xdb,0x28,0x2a,0xe1,
        0x7a,0xde,0x9c,0x2d,0xfd,0x86,0x11,0x19,0x73,0xf2,0xb4,0xae,0x5f,0x9e,0xcc,0x6d};
    if(!matches(p.pac,common2)) return "Preview needs Project+ Wii 3.2.1 common2.pac.";
    char dir[80],src[128];
    snprintf(dir,sizeof dir,"%.*s:/Project+/pf/plugfix",width,p.gct);
    if(mkdir(dir,0777) && errno!=EEXIST) return "Check free space and write access for Preview.";
    DIR* list=opendir(dir);
    if(!list) return "Cannot read Project+ pf/plugfix.";
    errno=0;
    bool clean=true;
    while(auto* e=readdir(list)) if(!known(e->d_name)) { clean=false; break; }
    if(errno) clean=false;
    if(closedir(list) || !clean) return "Unexpected files in pf/plugfix. Files kept.";
    // Use only known stock siblings already present on the selected drive.
    static Byte scratch[7080];
    for(auto& f:others) {
        snprintf(src,sizeof src,"%.*s:/Project+/pf/plugins/%s",width,p.gct,f.name);
        if(f.size>sizeof scratch || !matches(src,f.hash) || !readExact(src,scratch,f.size))
            return "Check Project+ Wii 3.2.1 plugins on this drive.";
        if(!stage(dir,f.name,scratch,f.size,f.hash)) return "Check pf/plugfix and free space. Files kept.";
    }
    if(!stage(dir,"PPOnline.rel",playerData,sizeof playerData,playerSha))
        return "Preview version changed. Check pf/plugfix.";
    return nullptr;
}

// Project+ 3.2.1 Source/Community/Syringe.asm loads sy_core from common2,
// type 1, index 18. Give this one instance of syLoadPlugins the "plugfix"
// directory. The archive on disk and the normal launcher stay unchanged.
// Both the original code list and the archive have been digest checked.
constexpr unsigned extraBytes=16;
static bool selectDirectory(Byte *codes,unsigned size) {
    constexpr unsigned header=0x18cc8,insert=0x18d68;
    static const Byte c2[]={0xc2,0x01,0x80,0x74,0,0,0,24};
    static const Byte before[]={0x7c,0x66,0x1b,0x78,0x80,0x6d,0xbc,0x18};
    if(size<insert+4 || memcmp(codes+header,c2,sizeof c2) ||
       memcmp(codes+insert-4,before,sizeof before)) return false;
    static const Byte folder[]={
        0x3d,0x80,0x66,0x69, // lis r12,0x6669
        0x61,0x8c,0x78,0x00, // ori r12,r12,0x7800
        0x91,0x86,0x10,0x3c, // stw r12,0x103c(r6) after mr r6,r3
        0x60,0x00,0x00,0x00  // pair boundary, r12 reloaded below
    };
    static_assert(sizeof folder==extraBytes,"C2 line count");
    memmove(codes+insert+extraBytes,codes+insert,size-insert);
    memcpy(codes+insert,folder,extraBytes);
    codes[header+7]+=extraBytes/8;
    return true;
}
}
