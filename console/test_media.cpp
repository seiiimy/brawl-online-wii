// Host regression test. Pass a disposable directory under the working directory.
#include <sys/stat.h>
#include <string.h>
#include <errno.h>
// Model FAT32 split lengths without allocating an entire dual-layer disc.
static long long sizes[3]={4000000000LL,4000000000LL,511160320LL};
static int mediaStat(const char *name,struct stat *entry) {
    if(strncmp(name,"RSBE01.is",9)) return stat(name,entry);
    int part=name[9]=='o'?0:name[9]-'0';
    if(part<0 || part>2 || !sizes[part]) {errno=ENOENT;return -1;}
    entry->st_mode=S_IFREG;
    entry->st_size=sizes[part];
    return 0;
}
#define stat(path,entry) mediaStat(path,entry)
#include "media.h"
#undef stat
#include <assert.h>
int main(int argc,char **argv) {
    assert(argc==2);
    assert(media::layout("sd:/wbfs/RSBE01/RSBE01.iso",false));
    assert(media::layout("sd:/wbfs/Game [RSBE01]/RSBE01.wbfs"));
    assert(!media::layout("sd:/games/RSBE01.iso",false));
    assert(!media::rawComplete("fixtures/other/game.iso"));
    assert(media::rawComplete("RSBE01.iso"));
    sizes[1]=0;
    assert(!media::rawComplete("RSBE01.iso"));
    sizes[1]=4000000001LL;
    sizes[2]--;
    assert(!media::rawComplete("RSBE01.iso"));
    sizes[1]--;
    sizes[2]=0;
    assert(!media::rawComplete("RSBE01.iso"));
    // A valid header under wbfs/title can pass the scan but miss Auto's name filter.
    assert(media::autoHint("fixtures/wbfs")==media::NoName);
    assert(media::autoHint("fixtures/visible")==media::NameFound);
    assert(media::autoHint("fixtures/absent")==media::NoName);
    int budget=256;
    assert(media::scan(argv[1],budget)==media::US);
    budget=256;
    assert(media::scan("fixtures/",budget)==media::US);
    assert(media::image("fixtures/other/game.iso",false)==media::US);
    budget=0;
    assert(media::scan(argv[1],budget)==media::Unknown);
    assert(media::image("fixtures/bad.iso",false)==media::Unknown);
    assert(media::image("fixtures/pal.iso",false)==media::Other);
    assert(media::image("fixtures/wbfs/title/disc.wbfs",true)==media::US);
    assert(media::image("fixtures/bad.wbfs",true)==media::Unknown);
    assert(media::image("fixtures/nonexistent.iso",false)==media::Unknown);
    assert(!strcmp(media::label(media::US),"US"));
}
