#pragma once
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>
#include <sys/stat.h>

// The wire MAC protects framing. The local SHA-256 pins authorize the content.
// Requests contain a fixed menu index and offset only.
namespace repair {
static bool absent(const char *path) {
    struct stat st;
    errno=0;
    return stat(path,&st)!=0 && errno==ENOENT;
}
static bool stagePath(const char* path,char (&tmp)[160]) {
    int n=snprintf(tmp,sizeof tmp,"%s.bwpart",path);
    if(n<=0 || n>=int(sizeof tmp) || !absent(tmp)) return false;
    const char *slash=strrchr(path,'/');
    if(!slash) return true; // current directory in the host fixture
    char parent[160];
    size_t count=slash-path;
    memcpy(parent,path,count);
    parent[count]=0;
    struct stat st;
    return stat(parent,&st)==0 && S_ISDIR(st.st_mode);
}
// Count missing files separately from custom files and I/O conflicts.
// Only the explicitly requested range can be staged.
struct Plan {
    unsigned missing=0,bytes=0;
    const char *blocked=nullptr;
    bool ready() const { return missing && !blocked; }
};
static Plan inspect(bool extra) {
    Plan plan;
    for(unsigned i=extra?coreMenuCount:0;i<(extra?totalMenuCount:coreMenuCount);++i) {
        const auto &asset=menuAssets[i];
        if(absent(asset.path)) {
            char tmp[160];
            if(!stagePath(asset.path,tmp)) { plan.blocked=asset.label; break; }
            ++plan.missing;
            plan.bytes+=asset.size;
        } else if(!matches(asset.path,asset.digest)) {
            plan.blocked=asset.label;
            break;
        }
    }
    return plan;
}
static bool restore(unsigned id) {
    const auto &asset=menuAssets[id];
    if(!absent(asset.path)) return matches(asset.path,asset.digest);
    char tmp[160];
    if(!stagePath(asset.path,tmp)) return false;
    // Never open a pre-existing file for writing, even after a power cut.
    int fd=open(tmp,O_WRONLY|O_CREAT|O_EXCL
#ifdef O_BINARY
        |O_BINARY
#endif
        ,0600);
    if(fd<0) return false;
    bool ok=true;
    for(unsigned pos=0;pos<asset.size;) {
        const unsigned len=asset.size-pos>524288?524288:asset.size-pos;
        if(!fetchMenuPart(id,pos,len) || write(fd,reply+20,len)!=(int)len) {
            ok=false;
            break;
        }
        pos+=len;
    }
    if(close(fd)!=0) ok=false;
    if(!ok || !matches(tmp,asset.digest) || !absent(asset.path) || rename(tmp,asset.path)!=0) {
        remove(tmp);
        return false;
    }
    return matches(asset.path,asset.digest);
}
static bool run(bool extra=false) {
    if(!inspect(extra).ready()) return false;
    for(unsigned i=extra?coreMenuCount:0;i<(extra?totalMenuCount:coreMenuCount);++i)
        if(!restore(i)) return false;
    auto finalPlan=inspect(extra);
    return !finalPlan.missing && !finalPlan.blocked && !checkMenus();
}
}
