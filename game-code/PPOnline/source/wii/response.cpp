#include "wii/ticket.h"

namespace wii {
namespace {
// Bounded JSON cursor. Protocol identifiers are ASCII without escapes.
// Unknown nested fields (rules, chat, ranks) are consumed, never searched for keys.
struct Text {
    const char* p;
    unsigned n;
    bool eq(const char* s) const {
        for(unsigned i=0;i<n;++i) if(!s[i] || s[i]!=p[i]) return false;
        return !s[n];
    }
    bool same(Text x) const {
        if(n!=x.n) return false;
        for(unsigned i=0;i<n;++i) if(p[i]!=x.p[i]) return false;
        return true;
    }
    bool token() const {
        if(!n) return false;
        for(unsigned i=0;i<n;++i) if(p[i]<33 || p[i]>126 || p[i]=='\\') return false;
        return true;
    }
};
bool digit(char c) { return c>='0' && c<='9'; }
struct Cursor {
    const char *p,*end;
    void ws() { while(p<end && (*p==' ' || *p=='\r' || *p=='\n' || *p=='\t')) ++p; }
    bool eat(char c) { if(p==end || *p!=c) return false; ++p; return true; }
    bool take(char c) { ws(); return eat(c); }
    bool literal(const char* s) {
        const char* q=p;
        while(*s) if(q==end || *q++!=*s++) return false;
        p=q; return true;
    }
    bool boolean(bool& value) {
        ws(); value=literal("true"); return value || literal("false");
    }
    bool string(Text& t) {
        if(!take('"')) return false;
        t.p=p;
        while(p<end) {
            unsigned char c=*p++;
            if(c=='"') { t.n=(unsigned)(p-1-t.p); return true; }
            if(c<32) return false;
            if(c=='\\') {
                if(p==end) return false;
                char e=*p++;
                if(e=='u') {
                    for(int i=0;i<4;++i) {
                        if(p==end) return false;
                        char h=*p++;
                        if(!digit(h) && !(h>='a'&&h<='f') && !(h>='A'&&h<='F')) return false;
                    }
                } else if(e!='"' && e!='\\' && e!='/' && e!='b' && e!='f' &&
                          e!='n' && e!='r' && e!='t') return false;
            }
        }
        return false;
    }
    bool digits() {
        const char* start=p;
        while(p<end && digit(*p)) ++p;
        return p!=start;
    }
    bool skip(unsigned depth=0) {
        ws();
        if(p==end || depth>10) return false;
        Text t;
        if(*p=='"') return string(t);
        bool obj=*p=='{';
        if(obj || *p=='[') {
            ++p;
            char close=obj?'}':']';
            if(take(close)) return true;
            do {
                if(obj && (!string(t) || !take(':'))) return false;
                if(!skip(depth+1)) return false;
            } while(take(','));
            return take(close);
        }
        if(literal("true") || literal("false") || literal("null")) return true;
        eat('-');
        if(!eat('0') && !digits()) return false;
        if(eat('.') && !digits()) return false;
        if(eat('E') || eat('e')) {
            if(!eat('+')) eat('-');
            if(!digits()) return false;
        }
        return true;
    }
    bool number(unsigned& value,unsigned limit) {
        value=0;
        if(p==end || !digit(*p)) return false;
        if(eat('0')) return true;
        while(p<end && digit(*p)) {
            value=value*10+(*p++-'0');
            if(value>limit) return false;
        }
        return true;
    }
};
bool address(Text t,Endpoint& out) {
    if(!t.n) return false;
    Cursor c={t.p,t.p+t.n};
    unsigned x;
    out.ip=0;
    for(int i=0;i<4;++i) {
        if(!c.number(x,255) || !c.eat(i==3?':':'.')) return false;
        out.ip=(out.ip<<8)|x;
    }
    if(!c.number(x,65535) || c.p!=c.end) return false;
    out.port=(unsigned short)x;
    return out.valid();
}
bool once(unsigned& mask,unsigned flag) {
    if(mask&flag) return false;
    mask|=flag; return true;
}
struct Player {
    Text uid;
    Endpoint external,lan;
    unsigned slot;
    bool local,hasLan;
    bool parse(Cursor& c) {
        unsigned mask=0;
        hasLan=false;
        if(!c.take('{')) return false;
        do {
            Text key,t;
            if(!c.string(key) || !key.token() || !c.take(':')) return false;
            if(key.eq("uid")) {
                if(!once(mask,1) || !c.string(uid) || !uid.token()) return false;
            } else if(key.eq("port")) {
                c.ws();
                if(!once(mask,2) || !c.number(slot,4) || !slot) return false;
            } else if(key.eq("isLocalPlayer")) {
                if(!once(mask,4) || !c.boolean(local)) return false;
            } else if(key.eq("ipAddress")) {
                if(!once(mask,8) || !c.string(t) || !address(t,external)) return false;
            } else if(key.eq("ipAddressLan")) {
                if(!once(mask,16) || !c.string(t)) return false;
                hasLan=t.n!=0;
                if(hasLan && !address(t,lan)) return false;
            } else if(key.eq("isBot")) {
                bool bot;
                if(!once(mask,32) || !c.boolean(bot) || bot) return false;
            } else if(!c.skip()) return false;
        } while(c.take(','));
        return c.take('}') && (mask&15)==15;
    }
};
}

TicketState parseReply(const char* bytes,unsigned n,TicketState stage,const char* uid,Match& result) {
    if(!bytes || !uid || !n || n>8192) return InvalidReply;
    Cursor c={bytes,bytes+n};
    Text type={},id={};
    unsigned mask=0;
    Player pair[2];
    bool host=false;
    if(!c.take('{')) return InvalidReply;
    do {
        Text key;
        if(!c.string(key) || !key.token() || !c.take(':')) return InvalidReply;
        if(key.eq("type")) {
            if(!once(mask,1) || !c.string(type)) return InvalidReply;
        } else if(key.eq("error")) {
            Text reason;
            if(!once(mask,2) || !c.string(reason) || !reason.n) return InvalidReply;
        } else if(key.eq("matchId")) {
            if(!once(mask,4) || !c.string(id) || !id.token() || id.n>=sizeof(result.id)) return InvalidReply;
        } else if(key.eq("isHost")) {
            if(!once(mask,8) || !c.boolean(host)) return InvalidReply;
        } else if(key.eq("players")) {
            if(!once(mask,16) || !c.take('[') || !pair[0].parse(c) || !c.take(',') ||
               !pair[1].parse(c) || !c.take(']')) return InvalidReply;
        } else if(!c.skip()) return InvalidReply;
    } while(c.take(','));
    if(!c.take('}')) return InvalidReply;
    c.ws();
    if(c.p!=c.end) return InvalidReply;
    if(stage==AwaitingAck && type.eq("create-ticket-resp"))
        return mask&2 ? Rejected : (mask==1 ? InQueue : InvalidReply);
    if(stage!=InQueue || !type.eq("get-ticket-resp")) return InvalidReply;
    if(mask&2) return Rejected;
    if(mask!=29) return InvalidReply;
    const Player& us=pair[pair[0].local?0:1];
    const Player& them=pair[pair[0].local?1:0];
    if(!us.local || them.local || !us.uid.eq(uid) || us.uid.same(them.uid) ||
       us.slot==them.slot) return InvalidReply;
    result.opponent=(us.external.ip==them.external.ip && them.hasLan)?them.lan:them.external;
    result.localPort=us.slot;
    result.remotePort=them.slot;
    result.host=host;
    for(unsigned i=0;i<id.n;++i) result.id[i]=id.p[i];
    result.id[id.n]=0;
    return Matched;
}
}
