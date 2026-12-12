#pragma once
namespace wii {
void matchSeeds(unsigned session,unsigned index,unsigned out[3]);
struct Fighter {
    unsigned kind,costume;
    unsigned char controls[60];
};
struct Setup {
    unsigned stage,asl;
    Fighter player[2];
};
// Mirror PeerData::MergeInitBlock for an ordinary first match.
inline bool mergeVariant(unsigned char* local,const unsigned char* host) {
    if(host[20]>15) return false;
    for(unsigned i=0;i<32;++i) if(i!=20 && local[i]!=host[i]) return false;
    local[20]=host[20];
    return true;
}
struct Signals {
    bool atS,applied,atStart,go;
    unsigned hash[2];
};
struct Offer {
    bool seeded,configured,suggestions,smallPieces;
    bool haveInit;
    unsigned char init[32];
    unsigned seed;
    Setup setup;
    Signals status;
};
// No writes to game memory here. Only the caller that actually installed the
// sync block and task order may confirm application on the joining console.
struct Barrier {
    Signals local;
    bool mismatch,countdown,started,scheduled;
    unsigned releaseAt;
    bool enter(unsigned hi,unsigned lo,bool host);
    bool observe(const Signals& peer,bool host,unsigned now,unsigned rtt,bool gekkoReady);
};
}
