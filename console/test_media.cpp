// Host regression test. Pass a disposable directory under the working directory.
#include "media.h"
#include <assert.h>
int main(int argc,char **argv) {
    assert(argc==2);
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
