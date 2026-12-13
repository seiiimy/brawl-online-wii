#pragma once
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>
#include <sys/stat.h>
#ifndef PLAY_LOG_ROOT
#define PLAY_LOG_ROOT "sd:/apps/brawl-wii-check/"
#endif
namespace playtrace {
static const char consent[]=PLAY_LOG_ROOT "play.opt";
enum Stage {Menu=1,Play,LeavingMenu,OpeningLoader,OpenFailed,ReadData,ReadFailed};
struct Record {
    unsigned char magic[4],nonce[8],stage[7];
};
static_assert(sizeof(Record)==19,"trace layout");
inline void path(char *out,int slot) {
    snprintf(out,96,PLAY_LOG_ROOT "play%d.trc",slot);
}
inline bool enabled() {
    FILE *f=fopen(consent,"rb");
    if(!f) return false;
    char buf[5];
    bool ok=fread(buf,1,5,f)==4 && feof(f) && !ferror(f) && !memcmp(buf,"PT01",4);
    fclose(f);
    return ok;
}
inline bool writeBytes(const char* name,const void* data,int n,bool append=false) {
    int flags=O_WRONLY|(append?O_APPEND:O_CREAT|O_EXCL);
#ifdef O_BINARY
    flags|=O_BINARY;
#endif
    int fd=open(name,flags,0600);
    if(fd<0) return false;
    bool ok=write(fd,data,n)==n && fsync(fd)==0;
    return close(fd)==0 && ok;
}
inline int readRecord(const char* name,Record& r) {
    FILE* f=fopen(name,"rb");
    if(!f) return 0;
    int n=int(fread(&r,1,sizeof r,f))-12;
    bool ok=n>0 && fgetc(f)==EOF && !ferror(f) && !memcmp(r.magic,"PT01",4);
    fclose(f);
    if(!ok) return 0;
    for(int i=0;i<n;i++)
        if(r.stage[i]<Menu || r.stage[i]>13 || (i && r.stage[i]<=r.stage[i-1])) return 0;
    return n;
}
#ifdef PLAY_TRACE_LAUNCHER
static char current[96];
static uint64_t session;
static int last;
static void start(Stage stage,uint64_t nonce) {
    last=0;
    if(!nonce || !enabled()) return;
    // Never truncate an older report, even if it is incomplete.
    Record r={{'P','T','0','1'},{},{(unsigned char)stage}};
    memcpy(r.nonce,&nonce,8);
    for(int i=0;i<8;i++) {
        path(current,i);
        struct stat st;
        if(stat(current,&st)==0 || errno!=ENOENT) continue;
        if(writeBytes(current,&r,13)) {last=stage; session=nonce;}
        break;
    }
}
static void mark(Stage stage) {
    if(!last || stage<=last || !enabled()) return;
    Record r;
    int n=readRecord(current,r);
    if(n && r.stage[n-1]==last && !memcmp(r.nonce,&session,8)) {
        unsigned char b=stage;
        if(writeBytes(current,&b,1,true)) last=stage;
    }
}
#else
static bool toggle() {
    bool off=enabled();
    if(off && remove(consent)) return false;
    // Do not upload records from an earlier consent period.
    for(int i=0;i<8;i++) {
        char name[96]; path(name,i);
        Record r;
        if(readRecord(name,r) && remove(name)) return false;
    }
    return off || writeBytes(consent,"PT01",4);
}
static void upload() {
    if(!enabled()) return;
    for(int i=0;i<8;i++) {
        char name[96]; path(name,i);
        Record r;
        int n=readRecord(name,r);
        if(!n) continue;
        Byte msg[64]={};
        memcpy(msg,"BPT1",4);
        wire::store(msg+4,1);
        memcpy(msg+8,r.nonce,8);
        unsigned lastStage=r.stage[n-1];
        wire::store(msg+16,lastStage);
        ui::draw("Sending Play stage...");
        bool sent=direct::request(msg) && wire::load(reply+16)==0 &&
            wire::load(reply+4)==lastStage;
        const char *labels[]={"","Menu","Play","Leaving menu","Opening loader",
            "Loader open failed","Loader data read","Loader read error",
            "New debug log","USB / mount hint","IOS hint","Image / partition hint",
            "File I/O hint","Other error hint"};
        snprintf(ui::report,sizeof ui::report,"%s / %s %08x",labels[lastStage],
                 sent?"sent":"pending",wire::load(msg+12));
        if(!sent) break;
        Record check;
        if(readRecord(name,check)!=n || memcmp(&check,&r,12+n) || remove(name)) break;
    }
}
#endif
}
