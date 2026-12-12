#pragma once
#include "wii/prediction.h"
namespace wii {
// Caller supplies a disjoint, simulation-only arena and preallocated storage.
// A write barrier MUST call before() before every mutation. Untracked writes
// cannot be recovered. This backend does not instrument Brawl's stores.
template<unsigned Bytes>
struct Journal {
    static_assert(Bytes && !(Bytes & (Bytes-1)), "power of two granule");
    enum { Slots=Prediction::Window };
    using Byte=unsigned char;
    struct Entry { unsigned block; Byte data[Bytes]; };
    struct Frame { int tag; unsigned count; };
    Frame frames[Slots];
    Entry* entries;
    Byte *base,*seen;
    unsigned size,capacity;
    int next;
    bool failed,open;

    bool init(Byte* arena,unsigned length,Entry* pool,unsigned count,Byte* bits,unsigned bitBytes) {
        failed=true;
        if(!arena || !length || length%Bytes || !pool || count<Slots ||
           !bits || bitBytes<((length/Bytes-1)/8+1)) return false;
        base=arena; size=length; entries=pool; capacity=count/Slots; seen=bits;
        for(auto& f:frames) f={-1,0};
        next=0; failed=false; open=false;
        return true;
    }
    bool begin(int slot,int frame) {
        if(failed || frame!=next || slot!=frame%Slots || frame>=0x40000000) return false;
        for(unsigned i=0;i<=(size/Bytes-1)/8;++i) seen[i]=0;
        frames[slot]={frame,0};
        ++next; open=true;
        return true;
    }
    bool before(unsigned offset,unsigned length) {
        if(failed || !open || !next || !length || offset>=size || length>size-offset) return false;
        unsigned slot=(next-1)%Slots;
        Frame& f=frames[slot];
        if(f.tag!=next-1) return false;
        for(unsigned b=offset/Bytes;b<=(offset+length-1)/Bytes;++b) {
            unsigned mask=1u<<(b&7);
            if(seen[b/8]&mask) continue;
            if(f.count==capacity) { failed=true; return false; }
            Entry& e=entries[slot*capacity+f.count++];
            e.block=b;
            for(unsigned j=0;j<Bytes;++j) e.data[j]=base[b*Bytes+j];
            seen[b/8]|=mask;
        }
        return true;
    }
    bool restore(int slot,int frame) {
        if(failed || frame<0 || frame>=next || next-frame>Slots || slot!=frame%Slots) return false;
        for(int i=next-1;i>=frame;--i)
            if(frames[i%Slots].tag!=i) return false;
        while(next>frame) {
            unsigned index=--next%Slots;
            Frame& f=frames[index];
            while(f.count) {
                const Entry& e=entries[index*capacity+--f.count];
                for(unsigned j=0;j<Bytes;++j) base[e.block*Bytes+j]=e.data[j];
            }
            f.tag=-1;
        }
        // No open write interval until begin() is called for replay.
        open=false;
        return true;
    }
};
}
