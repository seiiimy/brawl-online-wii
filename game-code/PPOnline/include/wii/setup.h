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
struct Signals {
    bool atS,applied,atStart,go;
    unsigned hash[2];
};
struct Offer {
    bool seeded,configured,suggestions,smallPieces;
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
