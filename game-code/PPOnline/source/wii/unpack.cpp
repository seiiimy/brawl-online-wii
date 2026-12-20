// Where Brawl puts a compressed file while it unpacks it.
//
// gfArchive's reader (text+0x15CA4) moves every compressed costume out of the way before it
// unpacks it: a block of the file's size from the Network heap (archive+0x18), a copy, the
// unpacking, the block freed again, all in one call. On a PC the Network heap is empty then. On
// a Wii this plugin lives in it, and 78 of Project+ 3.2.1's 854 costumes (Sheik's first one,
// 975,092 bytes; the biggest 1,096,170) no longer fit: the copy went to address 0 and the game
// stopped with a data exception on the loading screen, for either player's character.
//
// The block only has to exist during that one call, so it may come from any heap with room. An
// empty heap first: nothing else is placed in it meanwhile, so it is empty again afterwards.
#ifdef WII_PLAYER
#include <gf/gf_heap_manager.h>
#include <gf/gf_memory_pool.h>
#include <OS/OSError.h>
#include "online.h"
#include <sy_core.h>

namespace wii {
bool unpackAside; // rb_load.cpp: rollback has taken those heaps
typedef void* (*PoolAlloc)(gfMemoryPool*,unsigned,int);
static gfMemoryPool* roomFor(gfMemoryPool* network,unsigned size) {
    const unsigned need=size+64;
    if(network && network->getMaxFreeBlockSize()>=need) return network;
    gfMemoryPool* best=network;
    unsigned room=0;
    // With rollback on, the third and fourth fighters' heaps hold its snapshots; the fourth's has this
    // much left free for us. Never a fighter's own heap then: it needs the room for the unpacked file.
    gfMemoryPool* fourth=g_HeapInfos[Heaps::Fighter4Resource].m_memoryPool;
    const bool snapshots=__atomic_load_n(&unpackAside,__ATOMIC_RELAXED);
    if(snapshots && fourth && fourth->getMaxFreeBlockSize()>=need) return fourth;
    for(unsigned i=0;i<0x47;++i) {
        gfMemoryPool* pool=g_HeapInfos[i].m_memoryPool;
        const unsigned a=unsigned(pool), total=g_HeapInfos[i].m_size;
        if(!pool || pool==network || (a&31) || total<need ||
           !((a>=0x80400000 && a<0x81800000) || (a>=0x90000000 && a<0x93600000))) continue;
        const unsigned free=pool->getMaxFreeBlockSize();
        if(free<need) continue;
        // Nothing allocated (the pool's own header aside) beats any amount of room.
        const unsigned score=free+256>=total ? 0x80000000u+(0x7fffffffu-free) : free;
        if(score>room) { room=score; best=pool; }
    }
    return best;
}
extern "C" void* boUnpackBlock(gfMemoryPool* network,unsigned size,int align) {
    gfMemoryPool* pool=roomFor(network,size);
#ifdef WII_LOCAL
    if(pool!=network) OSReport("[BO-Local] unpack %u bytes in pool %08x\n",size,unsigned(pool));
#endif
    return ((PoolAlloc)0x80025c58)(pool,size,align);
}
// In place of the allocation's `bl` (0x80015CBC). The volatile registers are the call's.
__attribute__((naked)) static void unpackHook() {
    asm volatile(
        "bl boUnpackBlock\n\t"
        "lis 12,0x8001\n\t"
        "ori 12,12,0x5cc0\n\t"
        "mtctr 12\n\t"
        "bctr\n\t");
}
void installUnpack(CoreApi* api) {
    if(*(volatile unsigned*)0x80015cbc==0x4800ff9d)
        api->sySimpleHook(0x80015cbc,reinterpret_cast<void*>(unpackHook));
    else OSReport("[BO-Wii] unpack hook mismatch\n");
}
}
#endif
