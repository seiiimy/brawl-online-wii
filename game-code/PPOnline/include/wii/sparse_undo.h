#pragma once
#include "wii/prediction.h"

namespace wii {
// Offline experiment. A page changed during warmup gets a private copy.
// Other pages are represented by a checksum and three shared parity pages.
// On capture, subtract the new image. A bucket containing one changed page
// gives its XOR delta, which also cancels that page from the other buckets.
// Insufficient capacity or an undecodable group invalidates the window.
// Operate on disposable buffers only, never on the running guest.
struct SparseUndo {
    using U=unsigned;
    using Byte=unsigned char;
    enum { Page=256, Banks=3, Width=32, Buckets=Banks*Width, Slots=Prediction::Window };
    static_assert(sizeof(U)==4,"32 bit words required");
    struct Bucket { U count,index; };
    Bucket buckets[Buckets];
    U *checks,*parity,*copies,*fresh;
    Byte* log;
    U pages,hot,capacity,used,head,next,peak,unexpected;
    U lengths[Slots],coldBytes[Slots],hashes[Slots],ids[Slots],current;
    bool failed=true,ready=false;

    static U hash(const U* p,U n) {
        U a=2166136261u;
#ifdef __clang__
#pragma clang loop unroll_count(8)
#endif
        for(U i=0;i<n;++i) { a=(a^p[i])*16777619u; a=(a<<13)|(a>>19); }
        return a;
    }
    static U bucket(U page,U bank) {
        U z=page+0x9e3779b9u*(1+bank);
        z=(z^(z>>16))*0x7feb352du;
        z=(z^(z>>15))*0x846ca68bu;
        return bank*Width+((z^(z>>16))%Width);
    }
    static U digest(const U* src,U pages) {
        U v=2166136261u;
        for(U p=0;p<pages;++p) v=(v^hash(src+p*Page,Page))*16777619u;
        return v;
    }
    static void addPage(U* bank,U p,const U* src) {
        U* a=bank+bucket(p,0)*Page;
        U* b=bank+bucket(p,1)*Page;
        U* c=bank+bucket(p,2)*Page;
#ifdef __clang__
#pragma clang loop unroll_count(8)
#endif
        for(U i=0;i<Page;++i) {
            U x=src[i];
            a[i]^=x;
            b[i]^=x;
            c[i]^=x;
        }
    }
    void mix(U p,const U* src) {
        for(U i=0;i<Banks;++i) {
            U* out=parity+bucket(p,i)*Page;
            for(U j=0;j<Page;++j) out[j]^=src[j];
        }
    }
    void toggle(U p,bool add) {
        for(U i=0;i<Banks;++i) {
            auto& b=buckets[bucket(p,i)];
            if(add) ++b.count; else --b.count;
            b.index^=p;
        }
    }
    bool isHot(U p) const { return checks[p]<hot; }
    static U tag(const U* src) { return hash(src,Page)|0x80000000u; }
    void seed(const U* src) {
        for(U j=0;j<Buckets*Page;++j) parity[j]=0;
        for(U i=0;i<pages;++i,src+=Page) {
            if(isHot(i)) {
                U* out=copies+checks[i]*Page;
                for(U j=0;j<Page;++j) out[j]=src[j];
            } else {
                checks[i]=tag(src);
                mix(i,src);
            }
        }
        current=digest(src-pages*Page,pages);
    }
    // Both passes precede the first speculative input. No training trace
    // needs to be retained while the next image is produced.
    bool warm(const U* src,U words,U* pool,U poolWords) {
        failed=true;
        ready=false;
        if(!src || !pool || !words || words%Page || words/Page>65535 ||
           poolWords>0x3fffffffu || poolWords<=words/Page+Buckets*Page) return false;
        pages=words/Page;
        checks=pool;
        parity=pool+pages;
        copies=parity+Buckets*Page;
        capacity=poolWords-pages-Buckets*Page;
        for(U i=0;i<pages;++i) checks[i]=tag(src+i*Page);
        ready=true;
        return true;
    }
    bool start(const U* src) {
        if(!src || !ready || !pages) return false;
        ready=false;
        hot=0;
        for(U i=0;i<pages;++i)
            if(checks[i]!=tag(src+i*Page)) checks[i]=hot++;
        if(capacity<=hot*Page) return false;
        log=(Byte*)(copies+hot*Page);
        capacity=(capacity-hot*Page)*4;
        // On small images retain the new parity as we scan, trading
        // 96 KiB for a second pass over the unchanged pages.
        fresh=nullptr;
        if(pages<=2048 && capacity>Buckets*Page*4) {
            fresh=(U*)log;
            log+=Buckets*Page*4;
            capacity-=Buckets*Page*4;
        }
        used=head=next=peak=unexpected=0;
        for(U i=0;i<Slots;++i) { ids[i]=~0u; lengths[i]=0; }
        seed(src);
        failed=false;
        return true;
    }
    void put(U value,U bytes) {
        while(bytes--) {
            log[head]=Byte(value);
            value>>=8;
            if(++head==capacity) head=0;
            ++used;
        }
    }
    bool record(U page,const U* delta) {
        for(U j=0;j<Page;j+=16) {
            U flags=0,count=0;
            for(U k=0;k<16;++k) {
                U x=delta[j+k];
                U code=x>0xffffff?3:x>0xffff?2:x?1:0;
                flags|=code<<(2*k);
                if(code) count+=code+1;
            }
            if(!flags) continue;
            if(capacity-used<7+count) return false;
            put(page*(Page/16)+j/16,3);
            put(flags,4);
            for(U k=0;k<16;++k) {
                U code=(flags>>(2*k))&3;
                if(code) put(delta[j+k],code+1);
            }
        }
        return true;
    }
    // Hot pages are consecutive in copies. Compress their XORs using
    // word runs. The parity buffer is free between peeling and reseeding.
    // 0..63 zeros, 64..127 literals, 128..255 prior run + 16-bit distance.
    bool pack() {
        const U n=hot*Page;
        U* dict=parity;
        constexpr U entries=16384;
        static_assert(entries<=Buckets*Page,"temporary table must fit");
        for(U j=0;j<entries;++j) dict[j]=~0u;
        U literals=0;
        for(U i=0;i<n;) {
            U count=0,distance=0;
            if(!copies[i]) {
                while(count<64 && i+count<n && !copies[i+count]) ++count;
            } else {
                U key=(copies[i]*0x9e3779b9u)>>18;
                U prev=dict[key];
                dict[key]=i;
                if(prev<i && i-prev<=65535 && copies[prev]==copies[i]) {
                    distance=i-prev;
                    while(count<129 && i+count<n && copies[i+count]==copies[prev+count]) ++count;
                    if(count<2) count=0;
                }
            }
            if(!count) {
                ++i;
                if(++literals<64 && i<n) continue;
            }
            if(literals) {
                if(capacity-used<1+4*literals) return false;
                put(63+literals,1);
                for(U k=i-literals;k<i;++k) put(copies[k],4);
                literals=0;
            }
            if(!count) continue;
            if(capacity-used<(distance?3u:1u)) return false;
            if(distance) {
                put(126+count,1);
                put(distance,2);
            } else put(count-1,1);
            i+=count;
        }
        return true;
    }
    bool unpack(U& pos,U left) {
        U n=hot*Page,i=0;
        while(left) {
            U code=get(pos,1);
            --left;
            U count=code>=128?code-126:(code%64)+1;
            if(count>n-i) return false;
            if(code>=128) {
                if(left<2) return false;
                U distance=get(pos,2);
                if(!distance || distance>i) return false;
                left-=2;
                while(count--) { copies[i]=copies[i-distance]; ++i; }
            } else if(code>=64) {
                if(left<4*count) return false;
                left-=4*count;
                while(count--) copies[i++]=get(pos,4);
            } else while(count--) copies[i++]=0;
        }
        return i==n;
    }
    bool capture(const U* src) {
        if(!src || failed || next>=0x40000000u) return false;
        failed=true;
        U slot=next%Slots;
        used-=lengths[slot];
        U prior=used;
        hashes[slot]=current;
        U pending=0, sum=2166136261u;
        if(fresh) for(U i=0;i<Buckets*Page;++i) fresh[i]=0;
        for(auto& b:buckets) b={0,0};
        for(U p=0;p<pages;++p) {
            const U* in=src+p*Page;
            U value=hash(in,Page);
            sum=(sum^value)*16777619u;
            if(isHot(p)) {
                U* old=copies+checks[p]*Page;
                for(U j=0;j<Page;++j) old[j]^=in[j];
            } else {
                addPage(fresh?fresh:parity,p,in);
                value|=0x80000000u;
                if(checks[p]!=value) { toggle(p,true); ++pending; }
                checks[p]=value;
            }
        }
        if(fresh) for(U i=0;i<Buckets*Page;++i) parity[i]^=fresh[i];
        unexpected+=pending;
        while(pending) {
            U before=pending;
            for(U i=0;i<Buckets;++i) if(buckets[i].count==1) {
                U p=buckets[i].index;
                if(p>=pages || isHot(p)) return false;
                U* delta=parity+i*Page;
                if(!record(p,delta)) return false;
                for(U bank=0;bank<Banks;++bank) {
                    U other=bucket(p,bank);
                    if(other!=i)
                        for(U j=0;j<Page;++j) parity[other*Page+j]^=delta[j];
                }
                for(U j=0;j<Page;++j) delta[j]=0;
                toggle(p,false);
                --pending;
            }
            if(pending==before) return false;
        }
        for(U i=0;i<Buckets*Page;++i) if(parity[i]) return false;
        coldBytes[slot]=used-prior;
        if(!pack()) return false;
        lengths[slot]=used-prior;
        ids[slot]=next++;
        if(used>peak) peak=used;
        if(fresh) {
            U* old=parity;
            parity=fresh;
            fresh=old;
            current=sum;
            for(U p=0;p<pages;++p) if(isHot(p)) {
                U* out=copies+checks[p]*Page;
                for(U i=0;i<Page;++i) out[i]=src[p*Page+i];
            }
        } else seed(src);
        failed=false;
        return true;
    }
    U get(U& pos,U bytes) const {
        U x=0;
        for(U i=0;i<bytes;++i) {
            x|=U(log[pos])<<(8*i);
            if(++pos==capacity) pos=0;
        }
        return x;
    }
    bool restore(U* image,U target) {
        if(failed || !image || target>=next || next-target>Slots ||
           digest(image,pages)!=current) return false;
        for(U i=target;i<next;++i) if(ids[i%Slots]!=i) return false;
        failed=true;
        while(next>target) {
            U slot=(--next)%Slots, left=lengths[slot];
            head=(head+capacity-left)%capacity;
            U pos=head;
            if(coldBytes[slot]>left) return false;
            left=coldBytes[slot];
            while(left) {
                if(left<7) return false;
                U index=get(pos,3)*16,flags=get(pos,4);
                U page=index/Page;
                if(!flags || page>=pages || isHot(page)) return false;
                // Undo the corresponding stripe contributions along with
                // the game page. This preserves parity without a full rebuild.
                U base[Banks];
                for(U bank=0;bank<Banks;++bank)
                    base[bank]=bucket(page,bank)*Page+index%Page;
                left-=7;
                for(U j=0;j<16;++j) {
                    U code=(flags>>(2*j))&3;
                    if(code) {
                        if(left<code+1) return false;
                        U x=get(pos,code+1);
                        image[index+j]^=x;
                        for(U bank=0;bank<Banks;++bank) parity[base[bank]+j]^=x;
                        left-=code+1;
                    }
                }
            }
            if(!unpack(pos,lengths[slot]-coldBytes[slot])) return false;
            for(U p=0;p<pages;++p) if(isHot(p)) {
                const U* delta=copies+checks[p]*Page;
                for(U j=0;j<Page;++j) image[p*Page+j]^=delta[j];
            }

            used-=lengths[slot];
            lengths[slot]=0;
            ids[slot]=~0u;
        }
        // Only the target is observable. Require the digest at both
        // endpoints, and refresh the index for continued simulation.
        current=2166136261u;
        for(U p=0;p<pages;++p) {
            const U* in=image+p*Page;
            U value=hash(in,Page);
            current=(current^value)*16777619u;
            if(isHot(p)) {
                U* out=copies+checks[p]*Page;
                for(U j=0;j<Page;++j) out[j]=in[j];
            } else checks[p]=value|0x80000000u;
        }
        if(current!=hashes[target%Slots]) return false;
        failed=false;
        return true;
    }
};
}
