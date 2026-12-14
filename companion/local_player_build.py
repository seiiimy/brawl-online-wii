"""Prepare a disposable patched source copy for the loopback-only login check."""
from pathlib import Path
import sys

def prepare(path):
    folder=path/"game-code/PPOnline/source/wii"
    if (path/".git").exists() or not (path/"source.tar").is_file():
        raise ValueError("Expected a disposable source archive extraction")
    p=folder/"dwc_udp.cpp"
    s=p.read_text()
    a=s.index("alignas(32) char officialHost")
    b=s.index("#endif",a)
    s=s[:a]+'''static bool resolvePlayer(Endpoint& server) {
    server={0x7f000001,43314};
    unsigned i=0;
    for(char c:"127.0.0.1:43323") localAddress[i++]=c;
    return true;
}
'''+s[b:]
    assert "mm.brawlonline.net" not in s
    p.write_text(s,newline="\n")
    p=folder/"live_log.cpp"
    s=p.read_text().replace("return ip>>24==10 || ip>>20==0xac1 || ip>>16==0xc0a8;", "return ip==0x7f000001;")
    p.write_text(s,newline="\n")
    p=folder/"player.cpp"
    s=p.read_text().replace('#include "wii/player.h"','#include "wii/player.h"\n#include <OS/OSError.h>')
    s=s.replace('if(!readProfile()) {','if(!readProfile()) { OSReport("[BO-Local] missing profile\\n");')
    s=s.replace('verified=result==Authenticated;', 'OSReport("[BO-Local] auth %u\\n",unsigned(result)); verified=result==Authenticated;')
    s=s.replace('if(menu.connect(*socket,player,lan,ms)) menu.loginNotice=nullptr;', 'if(menu.connect(*socket,player,lan,ms)) { menu.loginNotice=nullptr; OSReport("[BO-Local] accepted\\n"); }')
    p.write_text(s,newline="\n")

if __name__=="__main__": prepare(Path(sys.argv[1]))
