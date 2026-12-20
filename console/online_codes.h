#pragma once
#ifdef BO_PREVIEW
#include "preview.h"
#endif

// The PC netplay codes skip prize notices on the way from sqBoot to the
// Online page. Keep the original codes on the drive for the normal launcher.
// This file is included inside namespace start after media verification.
static bool onlineFile(const char *dir,const char *name,const Byte *bytes,unsigned size) {
    char path[160],tmp[160];
    snprintf(path,sizeof path,"%s/%s",dir,name);
    snprintf(tmp,sizeof tmp,"%s/%s.tmp",dir,name);
    Byte digest[32];
    if(mbedtls_sha256_ret(bytes,size,digest,0)) return false;
    if(matches(path,digest)) return true;
    if(!writeExact(tmp,bytes,size) || !matches(tmp,digest)) return false;
    // These are disposable files inside our own cache. Never remove files
    // from Project+ or continue after a partial write.
    if(exists(path) && remove(path)) return false;
    return !rename(tmp,path) && matches(path,digest);
}

// Use the loader's gc.txt write list to install the USB driver before the
// first filesystem probe. The normal C0 installer stays in the GCT to
// handle code-handler restarts. USB file reads must never depend on an SD
// card or its asynchronous mount callback. Stock SD keeps its own check.
static bool usbReader(Byte* codes,Byte* gc,unsigned& length,unsigned capacity) {
    static_assert(usbAStart<usbBStart && usbBStart<sizeof usbGctTail &&
                  usbTable+32<=sizeof usbGctTail,"Bad USB driver offsets");
    static const Byte sdMount[]={0x22,0x56,0x64,0xec,0,0,0,0};
    constexpr unsigned gate=0x5988;
    if(memcmp(codes+gate,sdMount,sizeof sdMount)) return false;
    // Gecko 20 checks the physical_read function in PrFILE2's table.
    const Byte readSlot[]={0x20,0x41,0xf3,0xcc};
    memcpy(codes+gate,readSlot,4);
    memcpy(codes+gate+4,usbGctTail+usbTable+5*4,4);
    struct Region { unsigned base,begin,end; };
    const Region parts[]={
        {0x803ee1a0,usbAStart,usbBStart},
        {0x803ee9a0,usbBStart,sizeof usbGctTail},
        {0x8041f3b8,usbTable,usbTable+32}
    };
    for(const auto& region:parts) {
        for(unsigned i=region.begin;i<region.end;i+=4) {
            const Byte* p=usbGctTail+i;
            unsigned word=unsigned(p[0])<<24|unsigned(p[1])<<16|unsigned(p[2])<<8|p[3];
            int n=snprintf((char*)gc+length,capacity-length,"\r\npoke(%08X, %08X)",
                           region.base+i-region.begin,word);
            if(n<0 || unsigned(n)>=capacity-length) return false;
            length+=unsigned(n);
        }
    }
    if(length+3>capacity) return false;
    gc[length++]='\r';
    gc[length++]='\n';
    gc[length++]=0;
    return true;
}

static bool onlineCodes(Plan& p) {
    // Use the physical device for the loader, the current mount for libfat.
    const bool usb=!strcmp(p.codes,"-codespath=usb:/Project+");
    if(!usb && strcmp(p.codes,"-codespath=sd:/Project+")) {
#ifdef BO_PREVIEW
        return false;
#else
        return true;
#endif
    }
    const char *sep=strchr(p.gct,':');
    if(!sep || strcasecmp(sep,":/Project+/RSBE01.gct")) {
#ifdef BO_PREVIEW
        return false;
#else
        return true;
#endif
    }
    const int width=int(sep-p.gct);
    if(width<1 || width>4) return false;
    char dir[96],config[96];
#ifdef BO_PREVIEW
    constexpr const char *folder="/apps/brawl-wii-check/preview";
    constexpr unsigned reserve=preview::extraBytes;
#else
    constexpr const char *folder="/apps/brawl-wii-check/online";
    constexpr unsigned reserve=0;
#endif
    snprintf(dir,sizeof dir,"%.*s:%s",width,p.gct,folder);
    snprintf(config,sizeof config,"%.*s:/Project+/gc.txt",width,p.gct);
    static const Byte configHash[]={
        0x6e,0x26,0x3d,0xd6,0x25,0x41,0x59,0x53,0x3f,0x41,0xcc,0x3d,0xa4,0xe3,0xc7,0x65,
        0xd7,0x20,0x74,0x28,0x91,0xa1,0xb9,0xc6,0xe8,0x46,0xb7,0xab,0xb8,0x53,0xfa,0xe0};
    static Byte gc[20480];
    unsigned configSize=256;
    if(!matches(config,configHash) || !readExact(config,gc,configSize)) return false;
    // Project+ Source/Extras/Netplay.asm, "Skip prize unlock screen" (mawwwk).
    // Insert after the original E0 reset, before the C0 installer or SD terminator.
    // RSBE01 scratch allocation fallback. Only install on the expected instruction.
    // Network also holds PPOnline on Wii. If its temporary compressed copy does
    // not fit, borrow MenuInstance until the original gfHeapManager::free at
    // 80015d08. The final fighter allocation and decompression remain unchanged.
    // See usb-only/lab/costume.S and test_costume.py for the C2 payload.
    static const Byte extra[]={
        0x04,0x6f,0x5e,0xb0,0x48,0x00,0x00,0x10,
        0x20,0x01,0x5c,0xc0,0x7c,0x77,0x1b,0x78,
        0xc2,0x01,0x5c,0xc0,0x00,0x00,0x00,0x09,
        0x2c,0x03,0x00,0x00,0x40,0x82,0x00,0x3c,
        0x3d,0x60,0x80,0x49,0x81,0x4b,0x49,0xbc,
        0x81,0x33,0x00,0x18,0x7c,0x09,0x50,0x00,
        0x40,0x82,0x00,0x28,0x80,0x6b,0x4b,0xfc,
        0x2c,0x03,0x00,0x00,0x41,0x82,0x00,0x1c,
        0x7e,0xa4,0xab,0x78,0x38,0xa0,0x00,0x20,
        0x3d,0x80,0x80,0x02,0x61,0x8c,0x5c,0x58,
        0x7d,0x89,0x03,0xa6,0x4e,0x80,0x04,0x21,
        0x7c,0x77,0x1b,0x78,0x00,0x00,0x00,0x00,
        0xe0,0x00,0x00,0x00,0x80,0x00,0x80,0x00,
    };
    // scTitle state 15 returns result 1 for the idle replay. Use its
    // ordinary Start result (0) instead. The game loads
    // the demo costumes even before this decision, so both fixes are needed.
    static const Byte idle[]={
        0x20,0x6c,0xa4,0x84,0x38,0x00,0x00,0x01,
        0x04,0x6c,0xa4,0x84,0x38,0x00,0x00,0x00,
        0xe0,0x00,0x00,0x00,0x80,0x00,0x80,0x00,
    };
#if defined(BO_PRIZE_ONLY_LAB)
    constexpr unsigned extraSize=8;
#elif defined(BO_COSTUME_LAB)
    constexpr unsigned extraSize=sizeof extra;
#else
    constexpr unsigned extraSize=sizeof extra+sizeof idle;
#endif
    static Byte codes[0x80580000u-0x80566528u];
    static_assert(usbGctPrefix+extraSize+sizeof usbGctTail+reserve+32<=sizeof codes,"No room for ticket");
    static_assert(sizeof codes<=0x80580000u-0x80566528u,"Online GCT exceeds code area");
    unsigned size=usbGctPrefix+extraSize;
    if(usb) {
        if(!knownUsbGct(p.gct)) return false;
        memcpy(codes,usbGctCodes,usbGctPrefix);
        if(!usbReader(codes,gc,configSize,sizeof gc)) return false;
        memcpy(codes+size,usbGctTail,sizeof usbGctTail);
        size+=sizeof usbGctTail;
    } else {
        static const Byte sdHash[]={189,62,207,243,31,110,68,233,77,25,29,216,214,228,234,140,21,115,98,52,240,56,135,43,96,189,247,200,29,191,229,37};
        if(!matches(p.gct,sdHash) || !readExact(p.gct,codes,usbGctPrefix+8)) return false;
        memmove(codes+size,codes+usbGctPrefix,8);
        size+=8;
    }
#if !defined(BO_PRIZE_ONLY_LAB) && !defined(BO_COSTUME_LAB)
    memcpy(codes+usbGctPrefix,extra,sizeof extra);
    memcpy(codes+usbGctPrefix+sizeof extra,idle,sizeof idle);
#else
    memcpy(codes+usbGctPrefix,extra,extraSize);
#endif
#ifdef BO_PREVIEW
    p.issue=preview::prepare(p,width);
    if(p.issue || !preview::selectDirectory(codes,size)) return false;
    size+=reserve;
#endif
    if(mkdir(dir,0777) && errno!=EEXIST) return false;
    // Trailer follows the Gecko terminator. Also clear stale tickets on opt-out.
    memset(codes+size,0,sizeof codes-size);
    if(ui::consent) memcpy(codes+sizeof codes-32,gameTicket,32);
    size=sizeof codes;
    if(!onlineFile(dir,"gc.txt",gc,configSize) || !onlineFile(dir,"RSBE01.GCT",codes,size))
        return false;
    snprintf(p.codes,sizeof p.codes,"-codespath=%s:%s",usb?"usb":"sd",folder);
    return true;
}
