"""Windows x64 test with Python 3.12, pyenet==1.3.17 and the pinned ENet submodule.
All UDP traffic stays on loopback. No credentials or external services required.
"""
import ctypes as c
import json
from pathlib import Path
import socket
import subprocess
import tempfile
import time
import enet

root=Path("../..").resolve()
bin_dir=next((root/"toolchains").glob("kuribo-llvm-*/bin"))
lib=root/"dolphin/Externals/enet/enet"
temp=tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
p=Path(temp.name)
wrapper=p/"driver.cpp"
wrapper.write_text(r"""
#include "wii/ticket.h"
using namespace wii;
static Transport net;
#define API extern "C" __declspec(dllexport)
API int begin(unsigned ms, unsigned local, unsigned remote, int mode, const char* uid, const char* key, const char* lan) {
    net.tx.head=net.tx.tail=net.rx.head=net.rx.tail=0;
    net.server={0x7f000001,(unsigned short)remote};
    net.port=(unsigned short)local;
    net.set(Searching);
    Identity id={uid,key,"RED#1","Red","0.1.0","dev","Project+:00000000000000000000000000000000"};
    unsigned char code[32];
    unsigned count=mode==Direct ? lookupBytes("BLUE#1",code,sizeof(code)) : 0;
    return beginTicket(net,ms,id,(Request)mode,lan,code,count);
}
API int poll(unsigned ms) { return pollTicket(ms); }
API void cancel() { cancelTicket(); }
API int readTx(char* buf) {
    Packet* q=net.tx.front();
    if(!q) {
        if(net.state()==Switching) net.set(Playing);
        return 0;
    }
    int n=q->size;
    for(int i=0;i<n;i++) buf[i]=q->bytes[i];
    net.tx.pop();
    return n;
}
API int writeRx(char* buf,unsigned n) {
    Packet* q=net.rx.reserve();
    if(!q || n>MaxUdp) return 0;
    q->source=net.server;
    q->size=n;
    for(unsigned i=0;i<n;i++) q->bytes[i]=buf[i];
    net.rx.publish();
    return 1;
}
API int endpoint() {
    const Match* m=ticketResult();
    return m && m->localPort==1 && m->remotePort==2 && m->host &&
        m->opponent.same(net.peer) && net.peer.ip==0x7f000001 ? net.peer.port : 0;
}
API unsigned peerPort() {
    const Match* m=ticketResult();
    return m && m->opponent.same(net.peer) && net.peer.ip==0x7f000001 ? net.peer.port : 0;
}
API const char* matchId() { return ticketResult()?ticketResult()->id:nullptr; }
API int parse(char* buf,unsigned n) {
    Match match;
    return parseReply(buf,n,InQueue,"red",match);
}
""")
runtime=p/"memory.c"
runtime.write_text("""
#include <string.h>
void* memcpy(void* d,const void* s,size_t n) {
    for(size_t i=0;i<n;i++) ((char*)d)[i]=((const char*)s)[i];
    return d;
}
void* memset(void* d,int value,size_t n) {
    for(size_t i=0;i<n;i++) ((char*)d)[i]=(char)value;
    return d;
}
""")
units=[lib/(name+".c") for name in ("host","list","packet","peer","protocol")]
units.extend(Path("source/wii")/(name+".cpp") for name in ("mm","udp","response","ticket"))
objs=[]
for f in [wrapper,runtime,*units]:
    obj=p/(f.stem+".obj")
    subprocess.run([bin_dir/"clang.exe","--target=x86_64-pc-windows-msvc","-U_WIN32",
        "-O2","-fno-builtin","-fno-stack-protector","-Iinclude/wii/compat","-Iinclude",
        "-I"+str(lib/"include"),"-c",f,"-o",obj],check=True)
    objs.append(obj)
dll=p/"test.dll"
subprocess.run([bin_dir/"lld.exe","-flavor","link","/dll","/noentry","/nodefaultlib",
                "/out:"+str(dll),*objs],check=True)
client=c.CDLL(str(dll))
loop="127.0.0.1"
address=enet.Address(loop.encode(),0)
host=enet.Host(address,4,3,0,0)
port=host.address.port
print("Local ENet server",port)
players=[
    dict(uid="blue",port=2,isLocalPlayer=False,ipAddress="203.0.113.2:42002",
         ipAddressLan="127.0.0.1:43002",chatMessages=["z"*110]*16),
    dict(uid="red",port=1,isLocalPlayer=True,ipAddress="203.0.113.2:42001")]
match=dict(type="get-ticket-resp",matchId="local-1",isHost=True,players=players,
           stages=[1,2,3],rules={"teams":False,"names":["blue","red"]})
ack=dict(type="create-ticket-resp")
def data(obj):
    return json.dumps(obj,separators=(",",":")).encode()
def parse(obj):
    raw=data(obj) if isinstance(obj,dict) else obj
    return client.parse(raw,len(raw))
assert parse(match)==5
for bad in [dict(match,players=players[:1]),dict(match,players=players*2),
            dict(match,players=[dict(players[0],isLocalPlayer=True),players[1]]),
            dict(match,players=[players[0],dict(players[1],uid="alien")]),
            dict(match,players=[dict(players[0],port=1),players[1]]),
            dict(match,players=[dict(players[0],ipAddress="256.0.0.1:65536"),players[1]]),
            data(match)[:-1],data(match)+b'!',b'{"type":"get-ticket-resp","type":"a"}']:
    assert parse(bad)==10, bad
def exercise(mode,replies,expected,drop=False):
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind((loop,0))
        sock.setblocking(False)
        local=sock.getsockname()[1]
        start=time.monotonic()
        state=client.begin(100,local,port,mode,b"red",b"fake",f"127.0.0.1:{local}".encode())
        assert state==1,state
        sent=False
        buf=c.create_string_buffer(1472)
        while time.monotonic()-start<4:
            now=100+int(1000*(time.monotonic()-start))
            state=client.poll(now)
            while True:
                size=client.readTx(buf)
                if not size: break
                if drop: drop=False
                else: sock.sendto(buf.raw[:size],(loop,port))
            event=host.service(1)
            if event.type==enet.EVENT_TYPE_RECEIVE:
                assert event.channelID==0 and event.peer.address.port==local
                req=json.loads(event.packet.data)
                assert req["type"]=="create-ticket" and req["netcode"]==2
                assert req["platform"]=="wii" and req["engine"]=="wii-native"
                assert req["search"]==dict(mode=mode,connectCode=list("ＢＬＵＥ＃１".encode("shift_jis")) if mode==2 else [])
                assert not sent
                sent=True
                for r in replies:
                    event.peer.send(0,enet.Packet(data(r),enet.PACKET_FLAG_RELIABLE))
                host.flush()
            for _ in range(4):
                try: payload,src=sock.recvfrom(1600)
                except BlockingIOError: break
                assert src==(loop,port)
                assert client.writeRx(payload,len(payload))
            if state>=5: break
            if expected==7 and sent and not replies:
                state=client.poll(now+5001)
                break
        assert sent and state==expected,(sent,state,expected)
        assert client.endpoint()==(43002 if expected==5 else 0)
        client.cancel()
exercise(2,[ack,match],5,True)
exercise(1,[dict(ack,error="denied")],9)
exercise(2,[match],10)
exercise(1,[ack,dict(type="get-ticket-resp",error="declined")],9)
exercise(2,[],7)
exercise(1,[ack,match],5)
assert client.begin(0xffffff00,42001,port,2,b"red",b"fake",b"")==1
assert client.poll(10000)==7
client.cancel()
assert client.poll(10001)==6
print("PASS Direct, Unranked, loss, fragmentation, LAN, rejection, malformed replies, timeouts, cancel")
# Run only with an isolated, local staging instance and disposable users.
def staging_pair(red,blue,mm_port,mode):
    client.matchId.restype=c.c_char_p
    with tempfile.TemporaryDirectory() as d, socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        user=Path(d)/"blue.json"
        user.write_text(json.dumps(blue),encoding="utf8")
        sock.bind((loop,0))
        local=sock.getsockname()[1]
        sock.setblocking(False)
        assert red["connectCode"]=="RED#1" and blue["connectCode"]=="BLUE#1"
        assert client.begin(100,local,mm_port,mode,red["uid"].encode(),red["playKey"].encode(),
                            f"127.0.0.1:{local}".encode())==1
        args=[root/"server/target/debug/mmclient.exe","search","--server",f"{loop}:{mm_port}",
              "--user-json",user,"--lan-ip",loop,"--timeout-secs","12","--mode",
              "direct" if mode==2 else "unranked"]
        if mode==2: args+=["--code","RED#1"]
        buf=c.create_string_buffer(1472)
        start=time.monotonic()
        with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as proc:
            phases=[]
            while time.monotonic()-start<13:
                state=client.poll(100+int(1000*(time.monotonic()-start)))
                if not phases or state!=phases[-1]: phases.append(state)
                while True:
                    size=client.readTx(buf)
                    if not size: break
                    sock.sendto(buf.raw[:size],(loop,mm_port))
                for _ in range(4):
                    try: payload,src=sock.recvfrom(1600)
                    except BlockingIOError: break
                    assert src==(loop,mm_port)
                    assert client.writeRx(payload,len(payload))
                if state>=5: break
                time.sleep(0.002)
            out,err=proc.communicate(timeout=15)
            print("staging",mode,"states",phases,"mmclient exit",proc.returncode,flush=True)
            if out and proc.returncode: print(json.loads(out).get("error"))
            assert proc.returncode==0 and state==5
            other=json.loads(out)
            ticket=other["ticketResponse"]
            assert ticket["matchId"]==client.matchId().decode()
            assert client.peerPort()==other["localPort"]
            assert any(p["uid"]==red["uid"] and p["ipAddress"]==f"{loop}:{local}" for p in ticket["players"])
            print("PASS same match ID and both UDP endpoints",flush=True)
            client.cancel()
