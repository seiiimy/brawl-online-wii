#include "wii/lobby.h"
namespace wii {
Lobby room;
bool Pick::valid() const {
    if(css>255 || costume>255 || asl>0x1fff || (asl&128 && asl>255)) return false;
    if((costume&63)>31 || (costume&192)==192) return false;
    if(kind>17 && !(kind>=19 && kind<=43) && kind!=50 && kind!=51 && kind!=53 &&
       !(kind==255 && !ready)) return false;
    if(stage!=65535 && stage!=65534 &&
       (!stage || stage>127 || (stage>=38 && stage<=40) ||
        (stage>=52 && stage<=54) || (stage>=56 && stage<=63))) return false;
    return ready ? game==1 : game<=1;
}
namespace {
struct Out {
    char data[548];
    unsigned n;
    void put(char c) { if(n<sizeof(data)) data[n++]=c; }
    void str(const char* s) { while(*s) put(*s++); }
    void num(unsigned v) {
        char digits[10]; unsigned i=0;
        do { digits[i++]=(char)('0'+v%10); v/=10; } while(v);
        while(i) put(digits[--i]);
    }
    void flag(bool b) { str(b?"true":"false"); }
    bool send(Transport& net) { return n<sizeof(data) && net.send(data,n); }
};
bool announce(Lobby& l) {
    Out o;
    o.n=0;
    o.str(R"(C{"t":"st","v":1,"sp":1,"slot":)"); o.num(l.match.localPort-1);
    o.str(R"(,"host":)"); o.flag(l.match.host);
    o.str(R"(,"game":"RSBE01","match":0,"at_s":false,"applied":false,"at_start":false,"go":false,"lock":{"ready":)");
    const Pick& p=l.local;
    o.flag(p.ready);
    o.str(R"(,"css":)"); o.num(p.css);
    o.str(R"(,"kind":)"); o.num(p.kind);
    o.str(R"(,"costume":)"); o.num(p.costume);
    o.str(R"(,"stage":)"); o.num(p.stage);
    o.str(R"(,"asl":)"); o.num(p.asl&255);
    o.str(R"(,"aslh":)"); o.num(p.asl>>8);
    o.str(R"(,"game":)"); o.num(p.game);
    o.str(R"(,"team":255,"pv":")");
    const char* hex="0123456789abcdef";
    for(unsigned char b:p.controls) { o.put(hex[b>>4]); o.put(hex[b&15]); }
    o.str("\"}}");
    return o.send(*l.net);
}
}

unsigned Lobby::Assembly::add(const unsigned char* b,unsigned n) {
    if(n<=7 || n>1200 || b[0]!='F') return 0;
    unsigned key=0;
    for(unsigned i=0;i<4;++i) key|=unsigned(b[1+i])<<(8*i);
    const unsigned index=b[5],total=b[6],len=n-7;
    if(total<2 || total>31 || index>=total) return 0;
    if(!mask || key!=id) { id=key; count=total; mask=stride=tail=0; }
    if(count!=total || (mask&(1u<<index))) return 0;
    if(index+1==total) {
        tail=len;
        for(unsigned i=0;i<len;++i) last[i]=b[7+i];
    } else {
        if((len!=1193 && len!=541) || (stride && stride!=len) ||
           (total-1)*len>=sizeof(text)) return 0;
        stride=len;
        for(unsigned i=0;i<len;++i) text[index*len+i]=b[7+i];
    }
    mask|=1u<<index;
    if(mask!=(1u<<total)-1) return 0;
    mask=0;
    unsigned offset=stride*(total-1);
    if(tail>stride || offset+tail>sizeof(text)) return 0;
    for(unsigned i=0;i<tail;++i) text[offset+i]=last[i];
    return offset+tail;
}

bool Lobby::start(Transport& udp,unsigned now) {
    const Match* m=ticketResult();
    if(!m || udp.state()!=Playing || !m->opponent.same(udp.peer) || pollTicket(now)!=RawReady) return false;
    net=&udp;
    match=*m;
    local=Pick{};
    local.css=local.kind=255;
    local.stage=65535;
    remote=local;
    state=Waiting;
    seen=false; cursor=0;
    for(auto& probe:probes) probe.pending=false;
    parts.mask=pongs=rtt=0;
    heard=now; sent=now-50; pingAt=now-200;
    return true;
}
bool Lobby::select(const Pick& pick) {
    if(state==Silent || state==Left || !pick.valid()) return false;
    local=pick;
    sent-=50;
    return true;
}
RoomState Lobby::step(unsigned now) {
    if(state==Left || state==Silent) return state;
    if(net->state()!=Playing) return state=Silent;
    for(unsigned i=0;i<Slots;++i) {
        const Packet* q=net->receive();
        if(!q) break;
        const unsigned char* b=q->bytes;
        unsigned n=q->size;
        if(n==9 && b[0]=='P') {
            unsigned char pong[9]={'Q'};
            for(unsigned j=1;j<9;++j) pong[j]=b[j];
            net->send(pong,9);
        } else if(n==9 && b[0]=='Q') {
            for(auto& probe:probes) {
                if(!probe.pending) continue;
                bool same=true;
                for(unsigned j=1;j<9;++j) if(probe.bytes[j]!=b[j]) same=false;
                if(same) {
                    rtt=now-probe.when;
                    ++pongs;
                    probe.pending=false;
                    break;
                }
            }
        } else if(n>1 && (b[0]=='C' || b[0]=='F')) {
            bool frag=b[0]=='F';
            unsigned size=frag?parts.add(b,n):n-1;
            if(size) {
                Control msg=parseRoom(frag?parts.text:(const char*)b+1,size,match,remote);
                if(msg==StateMessage) { seen=true; heard=now; }
                if(msg==LeaveMessage) state=Left;
            }
        }
        net->release();
        if(state==Left) return state;
    }
    if(now-heard>=7200) return state=Silent;
    if(now-sent>=50 && announce(*this)) sent=now;
    if(now-pingAt>=200) {
        Probe& probe=probes[cursor++%8];
        unsigned char* ping=probe.bytes;
        ping[0]='P';
        unsigned long long us=(unsigned long long)now*1000;
        for(unsigned i=1;i<9;++i) { ping[i]=(unsigned char)us; us>>=8; }
        probe.when=now;
        probe.pending=net->send(ping,9);
        pingAt=now;
    }
    return state=(!seen || !pongs)?Waiting:(local.ready && remote.ready?BothLocked:Present);
}
void Lobby::leave() {
    if(state==Left || state==Silent) return;
    Out o;
    o.n=0;
    o.str(R"(C{"t":"leave","v":1,"slot":)"); o.num(match.localPort-1); o.put('}');
    for(unsigned i=0;i<3;++i) if(!o.send(*net)) break;
    state=Left;
}
}
