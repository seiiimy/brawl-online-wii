#pragma once
// Three attempts at the network, as Wi-Fi often needs: the first one can end before the console has joined the
// access point, and a first DNS question can go unanswered. A second attempt starts IOS's network again.
// A console without internet waits no longer for it: once 12 s have gone, no attempt is added.
namespace netup {
static bool start() {
    const uint64_t begun=gettime();
    for(int n=0;n<3;++n) {
        char ip[16]={};
        if(if_config(ip,nullptr,nullptr,true,3)>=0 && ip[0] && strcmp(ip,"0.0.0.0")) return true;
        if(ticks_to_millisecs(gettime()-begun)>12000) break;
        if(n<2) { net_deinit(); usleep(1000000); }
    }
    return false;
}
static hostent* find(const char* host) {
    for(int n=0;;++n) {
        hostent* h=net_gethostbyname(host);
        if(h && h->h_length==4 && h->h_addr_list && h->h_addr_list[0]) return h;
        if(n==2) return nullptr;
        usleep(500000);
    }
}
}
