#pragma once
#include <stdio.h>
#include <string.h>
#include <strings.h>
#include <dirent.h>
#include <sys/stat.h>
#include <errno.h>

// Local hints only. Never choose a write destination or start a title here.
namespace media {
enum Result { Unknown, Missing, Other, US };
static const char *label(Result r) {
    return r==US?"US":r==Other?"other":r==Missing?"-":"?";
}
// The launcher in worker/launcher_delta.py uses these top-level, case-sensitive
// name hints in Auto mode. A Wii header alone does not select USB in Auto.
enum AutoHint { NoName, NameFound, Unreadable };
static AutoHint autoHint(const char *folder) {
    DIR *d=opendir(folder);
    if(!d) return errno==ENOENT?NoName:Unreadable;
    AutoHint hint=Unreadable;
    for(unsigned left=512;left;--left) {
        errno=0;
        dirent *e=readdir(d);
        if(!e) { hint=errno?Unreadable:NoName;break; }
        const char *s=e->d_name;
        if(strstr(s,"Super Smash Bros. Brawl") || strstr(s,"RSBE01") ||
           strstr(s,"RSBP01") || strstr(s,"RSBJ01") || strstr(s,"RSBK01")) {
            hint=NameFound;break;
        }
    }
    closedir(d);
    return hint;
}
static Result image(const char *path, bool wbfs) {
    FILE *fp=fopen(path,"rb");
    if(!fp) return Unknown;
    unsigned char h[32]={};
    bool ok=fread(h,1,sizeof h,fp)==sizeof h;
    if(ok && wbfs) {
        ok=!memcmp(h,"WBFS",4) && h[8]>=9 && h[8]<=16 &&
           h[9]>=15 && h[9]<=26 && h[12]!=0;
        if(ok) {
            // Single-game file: disc info starts after the HD header.
            // The slot marker is not a WBFS block address.
            long offset=1L<<h[8];
            ok=!fseek(fp,offset,SEEK_SET) &&
               fread(h,1,sizeof h,fp)==sizeof h;
        }
    }
    fclose(fp);
    if(!ok || memcmp(h+24,"\x5d\x1c\x9e\xa3",4)) return Unknown;
    return !memcmp(h,"RSBE01",6)?US:Other;
}
static bool complete(const char *file) {
    char path[512];
    size_t len=strlen(file);
    if(len<6 || len>=sizeof path || strcasecmp(file+len-5,".wbfs")) return false;
    memcpy(path,file,len+1);
    FILE* f=fopen(file,"rb");
    if(!f) return false;
    unsigned char h[32];
    bool ok=fread(h,1,32,f)==32 && !memcmp(h,"WBFS",4) && h[8]>=9 && h[8]<=16 &&
            h[9]>=15 && h[9]<=26 && h[12]!=0;
    fclose(f);
    if(!ok) return false;
    unsigned long long sectors=0;
    for(unsigned i=4;i<8;i++) sectors=sectors*256+h[i];
    unsigned long long required=sectors<<h[8],total=0;
    unsigned first=0,last=0;
    for(unsigned i=0;i<10;i++) {
        if(i) path[len-1]='0'+i;
        struct stat st;
        if(stat(path,&st)) {
            if(!i || errno!=ENOENT) return false;
            break;
        }
        unsigned size=(unsigned)st.st_size;
        if(!S_ISREG(st.st_mode) || !size || size%512 || (i && (last!=first || size>first))) return false;
        if(!i) first=size;
        total+=size;
        last=size;
    }
    return total==required && total>=(1ull<<h[9]);
}
// Brawl Mod Loader's frag.c advances the last character for both WBFS
// and ISO. Unlike a WBFS, a raw disc has no virtual-to-physical map.
static bool rawComplete(const char* file) {
    char path[512];
    size_t len=strlen(file);
    if(len<5 || len>=sizeof path || strcasecmp(file+len-4,".iso")) return false;
    memcpy(path,file,len+1);
    unsigned long long total=0;
    bool gap=false;
    for(int i=0;i<10;i++) {
        if(i) path[len-1]='0'+i;
        struct stat st;
        if(stat(path,&st)) {
            if(!i || errno!=ENOENT) return false;
            gap=true;
            continue;
        }
        if(gap || !S_ISREG(st.st_mode)) return false;
        unsigned long long size=sizeof(st.st_size)>4 ? (unsigned long long)st.st_size : (unsigned)st.st_size;
        if(!size || size%512 || size>8511160320ull-total) return false;
        total+=size;
    }
    return total==8511160320ull;
}
static bool layout(const char *path,bool wbfs=true) {
    if(strncasecmp(path,"sd:/wbfs/",9)) return false;
    const char *name=path+9,*slash=strchr(name,'/');
    const char *canonical=wbfs?"RSBE01.wbfs":"RSBE01.iso";
    const char *suffix=wbfs?"[RSBE01].wbfs":"[RSBE01].iso";
    if(!slash) return !strcasecmp(name,canonical) ||
        (strlen(name)>strlen(suffix) && !strcasecmp(name+strlen(name)-strlen(suffix),suffix));
    size_t n=slash-name;
    if(strcasecmp(slash+1,canonical)) return false;
    return (n==6 && !strncasecmp(name,"RSBE01",6)) ||
           (n>=8 && !strncasecmp(name,"RSBE01_",7)) ||
           (n>=8 && !strncasecmp(slash-8,"[RSBE01]",8));
}
enum SdState { None, WrongPath, Iso, Incomplete, Ready, Multiple };
static SdState sdState=None;
static Result scan(const char *base,int &budget,int depth=0) {
    DIR *dir=opendir(base);
    if(!dir) return Unknown;
    Result result=Missing;
    for(;;) {
        errno=0;
        dirent *e=readdir(dir);
        if(!e) { if(errno) result=Unknown; break; }
        if(budget<=0) { result=Unknown; break; }
        --budget;
        const char *name=e->d_name;
        if(!strcmp(name,".") || !strcmp(name,"..")) continue;
        const char *ext=strrchr(name,'.');
        bool wbfs=ext && !strcasecmp(ext,".wbfs");
        bool candidate=wbfs || (ext && !strcasecmp(ext,".iso"));
        bool folder=depth==1 || (!depth && (!strcasecmp(name,"wbfs") || !strcasecmp(name,"games")));
        if(!folder && !candidate) continue;
        char path[512];
        const char *sep=*base && base[strlen(base)-1]=='/'?"":"/";
        int n=snprintf(path,sizeof path,"%s%s%s",base,sep,name);
        struct stat st;
        if(n<0 || n>=(int)sizeof path || stat(path,&st)) { result=Unknown; continue; }
        Result next=Missing;
        if(folder && S_ISDIR(st.st_mode)) next=scan(path,budget,depth+1);
        else if(candidate && S_ISREG(st.st_mode)) next=image(path,wbfs);
        if(next==US) {
            result=US;
            if(strncasecmp(path,"sd:/",4)) break;
            if(S_ISREG(st.st_mode)) {
                SdState s=wbfs ? (!layout(path)?WrongPath:!complete(path)?Incomplete:Ready)
                               : (!rawComplete(path)?Iso:!layout(path,false)?WrongPath:Ready);
                if(s==Ready && sdState==Ready) sdState=Multiple;
                else if(s>sdState) sdState=s;
            }
        }
        if(result!=US && (next==Unknown || (next==Other && result==Missing))) result=next;
    }
    closedir(dir);
    return result;
}
}
