#pragma once
#include "wii/inputs.h"
#include "wii/link.h"
namespace wii {
// Single pad producer, single game consumer. Like OnPadPassLocked, only
// accept the next consecutive target. An extended tick can capture the
// second field too. A delayed producer cannot publish after take().
struct EarlyPass {
    enum : unsigned { First=0x80000000u, Second=0x40000000u, Mask=0x3fffffffu };
    unsigned armed,window,carry;
    Link::Pad candidate[2];
    void arm(unsigned frame,unsigned start) {
        unsigned state=frame>=3 && frame<Mask?frame:0;
        if(state && state==carry) state|=First;
        carry=0;
        __atomic_store_n(&window,start,__ATOMIC_RELAXED);
        __atomic_store_n(&armed,state,__ATOMIC_RELEASE);
    }
    bool capture(unsigned at,unsigned field,const Link::Pad& pad,unsigned& frame) {
        unsigned state=__atomic_load_n(&armed,__ATOMIC_ACQUIRE);
        unsigned first=state&Mask;
        if(!first || (state&Second) || pad.data[56] || pad.data[63]!=1) return false;
        int elapsed=int(at-__atomic_load_n(&window,__ATOMIC_RELAXED));
        // The fixture uses two Gekko delay frames (3 before early input).
        unsigned target=first+((state&First)?1:0);
        if(earlyTarget(first-3,target-1,3,elapsed,field)!=int(target)) return false;
        auto& out=candidate[target&1];
        out=pad;
        out.data[57]=out.data[58]=out.data[59]=0;
        unsigned next=state|((state&First)?Second:First);
        if(!__atomic_compare_exchange_n(&armed,&state,next,false,
                                        __ATOMIC_RELEASE,__ATOMIC_RELAXED)) return false;
        frame=target;
        return true;
    }
    bool take(unsigned expected,Link::Pad& pad) {
        unsigned got=__atomic_exchange_n(&armed,0u,__ATOMIC_ACQUIRE);
        if(!(got&First) || (got&Mask)!=expected) return false;
        if(got&Second) carry=expected+1;
        pad=candidate[expected&1];
        return true;
    }
};
}
