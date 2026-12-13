#pragma once
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>
#include <sys/stat.h>

namespace repair {
static constexpr unsigned chunk=524288;
static_assert(totalMenuCount<=32,"Review repair mask width");
static bool absent(const char *path) {
    struct stat st;
    errno=0;
    return stat(path,&st)!=0 && errno==ENOENT;
}
static bool stagePath(const char* path,char (&tmp)[160]) {
    int n=snprintf(tmp,sizeof tmp,"%s.bwpart",path);
    if(n<=0 || n>=int(sizeof tmp)) return false;
    const char *slash=strrchr(path,'/');
    if(!slash) return true;
    char parent[160];
    size_t count=slash-path;
    memcpy(parent,path,count);
    parent[count]=0;
    struct stat st;
    return stat(parent,&st)==0 && S_ISDIR(st.st_mode);
}
static unsigned length(unsigned size,unsigned pos) {
    return size-pos>chunk?chunk:size-pos;
}
// Trust neither the extension nor the length alone. Never truncate a partial.
static bool resumePoint(unsigned id,const char *tmp,unsigned &pos) {
    pos=0;
    struct stat st;
    if(stat(tmp,&st)) return errno==ENOENT;
    const unsigned size=menuAssets[id].size;
    if(!S_ISREG(st.st_mode) || st.st_size<=0 || (uint64_t)st.st_size>size) return false;
    unsigned end=(unsigned)st.st_size;
    if(end!=size && end%chunk) return false;
    FILE *f=fopen(tmp,"rb");
    if(!f) return false;
    while(pos<end) {
        unsigned n=length(size,pos);
        if(fread(reply+20,1,n,f)!=n || !validPart(id,pos,n)) break;
        pos+=n;
    }
    bool ok=pos==end && fgetc(f)==EOF && !ferror(f);
    return fclose(f)==0 && ok;
}
struct Plan {
    bool extra=false;
    unsigned missing=0,bytes=0,mask=0;
    unsigned offset[totalMenuCount]={};
    const char *blocked=nullptr,*reason=nullptr;
    bool ready() const { return missing && !reason; }
};
static Plan inspect(bool extra) {
    Plan plan;
    plan.extra=extra;
    for(unsigned i=extra?coreMenuCount:0;i<(extra?totalMenuCount:coreMenuCount);++i) {
        const auto &asset=menuAssets[i];
        if(absent(asset.path)) {
            char tmp[160];
            if(!stagePath(asset.path,tmp)) plan.reason="Check folder";
            else if(!resumePoint(i,tmp,plan.offset[i])) plan.reason="Partial kept";
            if(!plan.reason) {
                ++plan.missing;
                plan.mask|=1u<<i;
                plan.bytes+=asset.size-plan.offset[i];
            }
        } else if(!matches(asset.path,asset.digest)) plan.reason="Changed or unreadable";
        if(plan.reason) { plan.blocked=asset.label; break; }
    }
    if(plan.ready()) plan.reason=spaceIssue(plan.bytes,plan.missing);
    return plan;
}
static const char *restore(unsigned id,unsigned pos) {
    const auto &asset=menuAssets[id];
    char tmp[160];
    unsigned current=0;
    if(!absent(asset.path) || !stagePath(asset.path,tmp) ||
       !resumePoint(id,tmp,current) || current!=pos) return "SD changed";
    while(pos<asset.size) {
        unsigned len=length(asset.size,pos);
        bool received=false;
        for(unsigned attempt=0;attempt<3;++attempt) {
            if(fetchMenuPart(id,pos,len,attempt) && validPart(id,pos,len)) {
                received=true;
                break;
            }
        }
        if(!received) return "Retry download";
        // Preserve the incoming bytes in the unused half of the reply buffer
        // while checking for a changed partial after a blocking network call.
        static_assert(sizeof(reply)>=20+2*chunk,"Repair needs the full reply buffer");
        if(!absent(asset.path)) return "Target changed";
        if(pos) {
            memcpy(reply+20+chunk,reply+20,len);
            if(!resumePoint(id,tmp,current) || current!=pos) return "Partial changed";
            memcpy(reply+20,reply+20+chunk,len);
        }
        // Free space can change while waiting for the network. Keep the last
        // verified boundary intact if the remaining file no longer fits.
        if(const char* error=spaceIssue(asset.size-pos,pos?0:1)) return error;
        int fd=open(tmp,O_WRONLY|(pos?O_APPEND:(O_CREAT|O_EXCL))
#ifdef O_BINARY
            |O_BINARY
#endif
            ,0600);
        if(fd<0) return "Cannot open SD";
        bool ok=write(fd,reply+20,len)==(int)len && syncPart(fd);
        if(close(fd)!=0 || !ok) return "SD write failed";
        pos+=len;
    }
    if(!matches(tmp,asset.digest)) return "Read-back failed";
    if(!absent(asset.path) || rename(tmp,asset.path)!=0) return "Cannot install";
    if(!matches(asset.path,asset.digest)) return "Check SD";
    return nullptr;
}
// Revalidate the exact file set and offsets shown at confirmation.
static const char *run(const Plan &approved) {
    if(!approved.ready()) return "Nothing approved";
    Plan now=inspect(approved.extra);
    if(now.reason) return now.reason;
    if(now.mask!=approved.mask || memcmp(now.offset,approved.offset,sizeof now.offset))
        return "Rescan SD";
    if(approved.extra && checkMenus()) return "Core menu changed";
    for(unsigned i=0;i<totalMenuCount;++i) {
        if(!(approved.mask & (1u<<i))) continue;
        if(const char *error=restore(i,approved.offset[i])) return error;
    }
    auto finalPlan=inspect(approved.extra);
    if(finalPlan.missing || finalPlan.reason || checkMenus()) return "Final check failed";
    return nullptr;
}
}
