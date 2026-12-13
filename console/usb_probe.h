#pragma once
// Only a numbered observation leaves the SD. No text, paths or local fingerprint.
namespace usbprobe {
static constexpr char state[]="usbprobe.dat";
struct Baseline { unsigned char magic[4]; uint32_t hash,bytes,modified; };
static bool eligible=false;
static bool baseline(Baseline& b) {
    return readExact(state,(Byte*)&b,sizeof b) && !memcmp(b.magic,"USB1",4);
}
static int classify(const char* s) {
    // Hints only. An error can be followed by a successful fallback.
    bool bad=strstr(s,"fail") || strstr(s,"error") || strstr(s,"timeout") || strstr(s,"not found");
    if(!bad) return 8;
    if(strstr(s,"usb") || strstr(s,"mount")) return 9;
    if(strstr(s,"ios")) return 10;
    if(strstr(s,"wbfs") || strstr(s,"rsbe01") || strstr(s,"partition")) return 11;
    if(strstr(s,"read") || strstr(s,"open")) return 12;
    return 13;
}
static int snapshot(Baseline& b,const Baseline* prior=nullptr) {
    b={{'U','S','B','1'},2166136261u,0,0};
    const char* path="sd:/debug.txt";
    struct stat st;
    if(stat(path,&st)) return errno==ENOENT?0:-1;
    if(!S_ISREG(st.st_mode) || st.st_size<0 || st.st_size>16*1024*1024) return -1;
    b.bytes=uint32_t(st.st_size);
    b.modified=uint32_t(st.st_mtime);
    FILE* f=fopen(path,"rb");
    if(!f) return -1;
    // Compare bounded 64 KiB windows. Do not classify an old appended prefix.
    long skip=b.bytes>65536?long(b.bytes-65536):0;
    if(fseek(f,skip,SEEK_SET)) {fclose(f);return -1;}
    bool appended=false;
    if(prior && prior->bytes && prior->bytes<b.bytes) {
        unsigned start=prior->bytes>65536?prior->bytes-65536:0;
        uint32_t hash=2166136261u;
        if(fseek(f,start,SEEK_SET)) {fclose(f);return -1;}
        for(unsigned i=start;i<prior->bytes;i++) {
            int c=fgetc(f);
            if(c==EOF) {fclose(f);return -1;}
            hash=(hash^unsigned(c))*16777619u;
        }
        appended=hash==prior->hash;
        if(fseek(f,skip,SEEK_SET)) {fclose(f);return -1;}
    }
    int stage=0;
    char line[256];
    unsigned len=0;
    for(unsigned i=unsigned(skip);i<b.bytes;i++) {
        int c=fgetc(f);
        if(c==EOF) {fclose(f);return -1;}
        b.hash=(b.hash^unsigned(c))*16777619u;
        if(appended && i<prior->bytes) continue;
        if(c>=32 && c<127 && len<sizeof line-1)
            line[len++]=char(c>='A' && c<='Z'?c+32:c);
        if(c=='\n' || i+1==b.bytes) {
            line[len]=0;
            int hint=classify(line);
            if(!stage || hint>8) stage=hint;
            len=0;
        }
    }
    fclose(f);
    return stage;
}
static bool ready() {
    return sdlaunch::entry(sdlaunch::usbFolder,sdlaunch::usbMeta);
}
static bool arm() {
    if(!eligible || !playtrace::enabled()) return false;
    Baseline b,old;
    if(snapshot(b)<0 || (!guard::absent(state) && !baseline(old))) return false;
    if(!ready() && (spaceIssue(2461000,3) || !sdlaunch::install(true))) return false;
    return writeExact(state,(const Byte*)&b,sizeof b);
}
static void disarm() {
    Baseline old;
    if(baseline(old)) remove(state);
}
static void collect() {
    Baseline old,b;
    if(!playtrace::enabled() || !baseline(old) || !ready()) return;
    int stage=snapshot(b,&old);
    if(stage<0) {snprintf(ui::report,sizeof ui::report,"Could not read debug.txt");return;}
    if(!stage || (b.hash==old.hash && b.bytes==old.bytes)) {
        snprintf(ui::report,sizeof ui::report,"No new debug.txt. Boot not confirmed.");
        return;
    }
    playtrace::Record r={{'P','T','0','1'},{},{(unsigned char)stage}};
    uint64_t id=gettime()^(uint64_t(time(nullptr))<<32);
    if(!id) return;
    memcpy(r.nonce,&id,8);
    for(int slot=0;slot<8;slot++) {
        char name[96];playtrace::path(name,slot);
        if(!guard::absent(name)) continue;
        if(playtrace::writeBytes(name,&r,13)) writeExact(state,(const Byte*)&b,sizeof b);
        return;
    }
    snprintf(ui::report,sizeof ui::report,"Queue full. Reopen after upload.");
}
}
