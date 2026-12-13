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
static Result image(const char *path, bool wbfs) {
    FILE *fp=fopen(path,"rb");
    if(!fp) return Unknown;
    unsigned char h[32]={};
    bool ok=fread(h,1,sizeof h,fp)==sizeof h;
    if(ok && wbfs) {
        ok=!memcmp(h,"WBFS",4) && h[8]>=9 && h[8]<=16 &&
           h[9]>=15 && h[9]<=26 && h[12]!=0;
        if(ok) {
            unsigned long long offset=(unsigned long long)h[12]<<h[9];
            ok=offset<=0x7fffffff && !fseek(fp,(long)offset,SEEK_SET) &&
               fread(h,1,sizeof h,fp)==sizeof h;
        }
    }
    fclose(fp);
    if(!ok || memcmp(h+24,"\x5d\x1c\x9e\xa3",4)) return Unknown;
    return !memcmp(h,"RSBE01",6)?US:Other;
}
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
        if(next==US) { result=US; break; }
        if(next==Unknown || (next==Other && result==Missing)) result=next;
    }
    closedir(dir);
    return result;
}
}
