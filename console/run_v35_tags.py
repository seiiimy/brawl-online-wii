# Test the real folder tag reader with a simulated release build.
import tempfile,subprocess,sys
from pathlib import Path
main=Path(__file__).with_name('main.cpp').read_text(encoding='utf8')
reader=main[main.index('__attribute__((used)) static const char buildTag'):main.index('static bool readExact(')]
source='#include <cstdio>\n#include <cstring>\n#include <cassert>\n#define CHECK_BUILD 35\n#define BO_STR2(x) #x\n#define BO_STR(x) BO_STR2(x)\n'+reader+r"""
int main(){
    assert(folderCurrent());
    auto check=[](size_t offset,const char *tag,bool expect){
        FILE *fp=fopen("boot.dol","wb");
        assert(fp && fseek(fp,offset,SEEK_SET)==0);
        assert(fputs(tag,fp)>=0 && fclose(fp)==0);
        assert(folderCurrent()==expect);
    };
    check(0,"no tag",false);
    check(0,"BOWII-BUILD-TAG:34;",false);
    check(0,"BOWII-BUILD-TAG:350;",false);
    for(int i=65536;i<65570;i++){
        check(i,buildTag,true);
        check(i,"BOWII-BUILD-TAG:38;",false);
        check(i,"BOWII-BUILD-TAG:35",false);
    }
}
"""
with tempfile.TemporaryDirectory() as d:
    host=Path(d)/"tags.cpp"
    host.write_text(source,encoding='utf8')
    binary=Path(d)/"tags.exe"
    subprocess.run([*(sys.argv[1:] or ["g++"]),"-std=c++17","-Wall","-Werror",str(host),"-o",str(binary)],check=True)
    subprocess.run([str(binary)],cwd=d,check=True)
print("PASS v35 build tag, missing file, older, untagged, truncated and split tags")
