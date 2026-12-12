#include "gekkonet.h"
#include "wii/link.h"
#include <cassert>
#include <cstdio>
#include <cstring>
#include <chrono>
#include <thread>
#include <cstdlib>
using namespace wii;
static Transport net;
static Link& wi=link1v1;
static char remote[]="p1";
static int compressed,plain;
static void pcSend(GekkoNetAddress*,const char* bytes,int n) {
    assert(n>0 && n<=1199);
    unsigned char buf[1200]={'G'};
    memcpy(buf+1,bytes,n);
    if(buf[1]==1) (buf[13]?compressed:plain)++;
    if(!wi.accept(buf,n+1,net)) {
        fprintf(stderr,"packet rejected type=%d len=%d\n",buf[1],n);
        abort();
    }
}
static GekkoNetResult** pcReceive(int* count) {
    static GekkoNetResult data[4],*ptr[4];
    static unsigned char buffers[4][1200];
    *count=0;
    while(auto q=net.tx.front()) {
        int i=(*count)++;
        assert(i<4 && q->bytes[0]=='G');
        memcpy(buffers[i],q->bytes+1,q->size-1);
        data[i]={{remote,2},q->size-1,buffers[i]};
        ptr[i]=data+i;
        net.tx.pop();
    }
    return ptr;
}
static Link::Pad sample(unsigned f,unsigned side) {
    Link::Pad p={};
    for(unsigned i=0;i<(f%2?64:3);++i) p.data[i]=(unsigned char)(f*11+i*7+side);
    return p;
}
static void checkPackets() {
    Link trial={};
    assert(trial.begin(12,0));
    unsigned char response[]={'G',5,12,0,2,9,0};
    for(int i=0;i<4;++i) assert(trial.accept(response,sizeof response,net));
    assert(trial.ready());
    unsigned char packet[]={'G',1,12,0,0,1,0,0,0,1,0,2,0,1,2,0,0,0,64,7};
    for(unsigned n=0;n<sizeof packet;++n) assert(!trial.accept(packet,n,net));
    packet[18]=65;
    assert(!trial.accept(packet,sizeof packet,net));
    packet[18]=64;
    assert(trial.accept(packet,sizeof packet,net) && !trial.received && !trial.ackPending);
    assert(trial.accept(packet,sizeof packet,net) && !trial.conflict);
    packet[5]=0;
    assert(trial.accept(packet,sizeof packet,net) && trial.received==2 && trial.ackPending);
    packet[19]=8;
    assert(!trial.accept(packet,sizeof packet,net) && trial.conflict && !trial.ready());
}
int main() {
    checkPackets();
    net.set(Playing);
    assert(wi.begin(12345,0));
    GekkoSession* pc=nullptr;
    assert(gekko_create(&pc,GekkoGameSession));
    GekkoConfig cfg={};
    cfg.num_players=2; cfg.input_prediction_window=8; cfg.input_size=64; cfg.state_size=4;
    gekko_start(pc,&cfg);
    GekkoNetAdapter adapter{pcSend,pcReceive,[](void*){}};
    gekko_net_adapter_set(pc,&adapter);
    GekkoNetAddress addr{remote,2};
    int me=gekko_add_actor(pc,GekkoLocalPlayer,nullptr);
    gekko_add_actor(pc,GekkoRemotePlayer,&addr);
    bool started=false;
    int frames=0;
    for(unsigned tick=0;tick<500 && frames<240;++tick) {
        wi.pump(net,tick*10);
        gekko_network_poll(pc);
        int n=0;
        if(!started) gekko_update_session(pc,&n);
        auto events=gekko_session_events(pc,&n);
        for(int i=0;i<n;++i) if(events[i]->type==GekkoSessionStarted) started=true;
        if(!started || !wi.ready()) {
            std::this_thread::sleep_for(std::chrono::milliseconds(1));
            continue;
        }
        auto local=sample(frames,0),other=sample(frames,1);
        if(wi.submitted==(unsigned)frames) {
            assert(wi.submit(frames,other));
            gekko_add_local_input(pc,me,local.data);
        }
        wi.pump(net,tick*10+9);
        gekko_network_poll(pc);
        if(wi.received<=(unsigned)frames || wi.acked<=(unsigned)frames) continue;
        auto batch=gekko_update_session(pc,&n);
        for(int i=0;i<n;++i) {
            auto& ev=*batch[i];
            if(ev.type==GekkoSaveEvent) {
                *ev.data.save.state_len=4;
                *ev.data.save.checksum=0;
                memset(ev.data.save.state,0,4);
            } else if(ev.type==GekkoAdvanceEvent) {
                auto& a=ev.data.adv;
                assert(a.frame==frames && a.input_len==128);
                Link::Pad x,y;
                assert(wi.consume(frames,x,y));
                assert(!memcmp(a.inputs,y.data,64) && !memcmp(a.inputs+64,x.data,64));
                assert(!memcmp(x.data,other.data,64) && !memcmp(y.data,local.data,64));
                ++frames;
            }
        }
    }
    printf("PC started=%d sync=%u submitted=%u received=%u acked=%u frames=%d compressed=%d plain=%d\n",
           started,wi.syncs,wi.submitted,wi.received,wi.acked,frames,compressed,plain);
    fflush(stdout);
    assert(frames==240 && compressed && plain);
    gekko_destroy(&pc);
}
