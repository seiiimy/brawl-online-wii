#pragma once
#include "wii/inputs.h"
#include "wii/link.h"
namespace wii {
// One early opportunity per game tick. The controller thread publishes a
// complete candidate only while the game thread still wants that frame.
// A late pass losing the CAS cannot send an alternate authoritative pad.
struct EarlyPass {
    enum : unsigned { Committed=0x80000000u };
    unsigned armed,window;
    Link::Pad candidate;
    void arm(unsigned frame,unsigned start) {
        __atomic_store_n(&window,start,__ATOMIC_RELAXED);
        __atomic_store_n(&armed,frame,__ATOMIC_RELEASE);
    }
    bool capture(unsigned at,unsigned field,const Link::Pad& pad,unsigned& frame) {
        unsigned f=__atomic_load_n(&armed,__ATOMIC_ACQUIRE);
        if(f<3 || f>=0x40000000u || pad.data[56] || pad.data[63]!=1) return false;
        int elapsed=int(at-__atomic_load_n(&window,__ATOMIC_RELAXED));
        // Fixture delay 3, reduced to 2 for early Wii controller sampling.
        if(earlyTarget(f-3,f-1,3,elapsed,field)!=int(f)) return false;
        candidate=pad;
        candidate.data[57]=candidate.data[58]=candidate.data[59]=0;
        frame=f;
        return __atomic_compare_exchange_n(&armed,&f,frame|Committed,false,
                                           __ATOMIC_RELEASE,__ATOMIC_RELAXED);
    }
    bool take(unsigned expected,Link::Pad& pad) {
        unsigned got=__atomic_exchange_n(&armed,0u,__ATOMIC_ACQUIRE);
        if(got!=(expected|Committed)) return false;
        pad=candidate;
        return true;
    }
};
}
