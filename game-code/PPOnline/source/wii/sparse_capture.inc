// Read-only mixed-game experiment. Included by staging.cpp only.
// The only mutable storage is a private Network allocation. No restore
// or scatter into the game is allowed while a peer is connected.
struct MatchCapture {
    using U=unsigned;
    using Span=SparseLayout::Span;
    enum { Budget=736*1024, Chunk=8192 };
    SparseUndo undo;
    SparseLayout layout;
    Span spans[SparseLayout::MaxSpans];
    StaticRegion tracked[9];
    U used,words,peak,scan,build,init,high;
    U tail[256];

    U* workspace() { return (U*)(this+1); }
    bool add(U address,U bytes) {
        if(!bytes || bytes%4 || !validRange(address,bytes) ||
           bytes>0x180000 || used==SparseLayout::MaxSpans) return false;
        U i=used;
        while(i && (U)spans[i-1].data>address) {
            spans[i]=spans[i-1];
            --i;
        }
        spans[i]={(U*)address,bytes/4};
        words+=bytes/4;
        ++used;
        return true;
    }
    bool stable(bool first) {
        static const unsigned char ids[]={2,0x1b,0x1c,0x12,0x13,0x16,0x17,0x1a,0x1f};
        auto table=(volatile U*)0x80494958;
        for(U i=0;i<9;++i) {
            U a=table[ids[i]*4+1],n=table[ids[i]*4+2];
            if(!n || (n&31) || n>0x800000 || !validRange(a,n)) return false;
            if(first) tracked[i]={a,n};
            else if(tracked[i].address!=a || tracked[i].bytes!=n) return false;
        }
        // Sarahkittyy's ReadModuleSections, restricted to the verified
        // sora_melee BSS of this fixture.
        U m=*(volatile U*)0x800030c8;
        for(U i=0;i<64 && validRange(m,0x34);++i) {
            auto mod=(volatile U*)m;
            if(mod[0]==27) {
                U t=mod[4];
                return mod[3]>6 && mod[3]<=64 && *(volatile unsigned char*)(m+0x33)==6 &&
                       validRange(t,8*mod[3]) && ((volatile U*)t)[12]==0x80b84dc0 &&
                       ((volatile U*)t)[13]==36072 && *(volatile U*)0x805a0040==0x805bacc0;
            }
            m=mod[1];
        }
        return false;
    }
    // Four interleaved groups. Compare each group two ticks apart.
    // Reuse hash storage for change flags before allocating the journal.
    void scanPart(U phase) {
        U index=0;
        for(U i=3;i<9;++i) {
            U addr=tracked[i].address,n=tracked[i].bytes;
            for(U j=0;j<n;j+=Chunk,++index) {
                if(index%4!=(phase/4)*2+phase%2) continue;
                U bytes=n-j<Chunk?n-j:Chunk;
                U v=SparseUndo::hash((const U*)(addr+j),bytes/4);
                U& old=workspace()[index];
                old=(phase&2)?U(old!=v):v;
            }
        }
    }
    bool resources() {
        U index=0;
        for(U i=3;i<9;++i) {
            U addr=tracked[i].address,n=tracked[i].bytes;
            U begin=0,end=0;
            for(U j=0;j<n;j+=Chunk) {
                if(workspace()[index++]) {
                    U lo=j>4*Chunk?j-4*Chunk:0;
                    if(lo>end && end && !add(addr+begin,end-begin)) return false;
                    if(!end || lo>end) begin=lo;
                    end=j+5*Chunk<n?j+5*Chunk:n;
                }
            }
            if(end && !add(addr+begin,end-begin)) return false;
        }
        return true;
    }
    bool prepare() {
        used=words=peak=high=0;
        for(auto r:auditRegions)
            if(r.address!=0x807824d4 && !add(r.address,r.bytes)) return false;
        for(U i=0;i<3;++i)
            if(!add(tracked[i].address,tracked[i].bytes)) return false;
        if(!add(0x80b84dc0,36072) || !add(0x901812a0,24) ||
           !add(0x805bad00,512) || !resources()) return false;
        for(U i=1;i<used;++i)
            if((U)spans[i-1].data+4*spans[i-1].words>(U)spans[i].data) return false;
        U pad=(-words)&255;
        if(pad) {
            if(used==SparseLayout::MaxSpans) return false;
            memset(tail,0,sizeof(tail));
            spans[used++]={tail,pad};
            words+=pad;
        }
        U* pool=workspace();
        U left=(Budget-sizeof(*this))/4;
        if(!layout.build(spans,used,words,pool,left)) return false;
        undo.mapped=layout.pages;
        layout.transfer(false);
        return undo.warm(layout.pages[0],words,pool,left);
    }
};
static bool auditFighters(unsigned tick) {
    if(tick<230) return true;
    unsigned step=(tick-230)%300;
#ifdef WII_SPARSE_STRESS
    constexpr unsigned Last=266;
#else
    constexpr unsigned Last=74;
#endif
    if(step>Last || step==9) return true;
    unsigned t;
    asm volatile("mftb %0":"=r"(t)::"memory");
    if(!step) {
        releaseAudit();
        auto net=(gfMemoryPool*)gfHeapManager::getHeap(Heaps::Network);
        if(net && net->getMaxFreeBlockSize()>=MatchCapture::Budget+32768)
            heapCopy=(unsigned char*)gfHeapManager::alloc(Heaps::Network,MatchCapture::Budget);
        if(heapCopy) new(heapCopy) MatchCapture;
        else OSReport("[BO-Wii] sparse unavailable tick=%u\n",tick);
    }
    if(!heapCopy) return true;
    auto p=(MatchCapture*)heapCopy;
    bool ok=p->stable(!step);
    if(ok) {
        if(step<8) p->scanPart(step);
        else if(step==8) ok=p->prepare();
        else {
            p->layout.transfer(false);
            auto src=p->layout.pages[0];
            ok=step==10?p->undo.start(src):p->undo.capture(src);
        }
    }
    unsigned end;
    asm volatile("mftb %0":"=r"(end)::"memory");
    if(!ok) {
        OSReport("[BO-Wii] sparse rejected tick=%u step=%u left=%u changed=%u reason=%u unresolved=%u\n",tick,step,
                 step>10?p->undo.capacity-p->undo.used:0,step>10?p->undo.unexpected:0,p->undo.reason,p->undo.unresolved);
        releaseAudit();
    } else {
        unsigned dt=end-t;
        if(step<8) {
            if(!step || dt>p->scan) p->scan=dt;
        } else if(step==8) p->build=dt;
        else if(step==10) p->init=dt;
        else if(dt>p->peak) p->peak=dt;
        if(step>=10) {
            unsigned bytes=MatchCapture::Budget-p->undo.capacity+p->undo.used;
            if(bytes>p->high) p->high=bytes;
        }
        if(step==17 || step==14 || step==16 || (step>17 && (step-10)%8==0)) {
            OSReport("[BO-Wii] sparse tick=%u depth=%u image=%u hot=%u bytes=%u peak=%u scan=%u build=%u init=%u\n",
                tick,p->undo.next,p->words*4,p->undo.hot,p->high,
                p->peak,p->scan,p->build,p->init);
        }
        if(step==Last) releaseAudit();
    }
    return true;
}
