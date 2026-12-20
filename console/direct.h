#pragma once
#include <bearssl.h>
#include <time.h>
#include "build/channel.h"
extern "C" {
extern const br_x509_trust_anchor wii_roots[];
extern const unsigned wii_root_count;
}
namespace direct {
static const char host[]="brawl-wii-updates.firescribe-share-worker.workers.dev";
static br_ssl_client_context client;
static br_x509_minimal_context cert;
static br_sslio_context stream;
alignas(32) static Byte buffer[BR_SSL_BUFSIZE_BIDI];
static uint64_t start;
static int receive(void* ctx,unsigned char* p,size_t n) {
    if(ticks_to_millisecs(gettime()-start)>24000) return -1;
    int k=net_read(*(int*)ctx,p,n);
    if(k>0) start=gettime();   // v32: 24 s without data, not 24 s total (including slow Wi-Fi)
    return k>0?k:-1;
}
static int send(void* ctx,const unsigned char* p,size_t n) {
    if(ticks_to_millisecs(gettime()-start)>24000) return -1;
    int k=net_write(*(int*)ctx,p,n);
    if(k>0) start=gettime();   // v32: 24 s without data, not 24 s total (including slow Wi-Fi)
    return k>0?k:-1;
}
static int stage=0;
static bool request(Byte* msg) {
    stage=1;
    if(!wire::mac(channel,msg,32,msg+32)) return false;
    char ip[16]={};
    if(if_config(ip,nullptr,nullptr,true,3)<0) return false;
    stage=2;
    auto* h=net_gethostbyname(host);
    if(!h || h->h_length!=4 || !h->h_addr_list || !h->h_addr_list[0]) return false;
    sockaddr_in dst{};
    dst.sin_len=sizeof dst; dst.sin_family=AF_INET; dst.sin_port=htons(443);
    memcpy(&dst.sin_addr.s_addr,h->h_addr_list[0],4);
    int fd=net_socket(AF_INET,SOCK_STREAM,0);
    if(fd<0) return false;
    struct End { int fd; ~End(){net_close(fd);} } end{fd};
    timeval timeout={6,0};
    net_setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&timeout,sizeof timeout);
    net_setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&timeout,sizeof timeout);
    stage=3;
    start=gettime();
    if(net_connect(fd,(sockaddr*)&dst,sizeof dst)) return false;
    br_ssl_client_init_full(&client,&cert,wii_roots,wii_root_count);
    time_t now=time(nullptr);
    if(now<=0) return false;
    br_x509_minimal_set_time(&cert,719528+now/86400,now%86400);
    br_ssl_engine_set_buffer(&client.eng,buffer,sizeof buffer,1);
    uint64_t noise[4]={gettime(),uint64_t(now),start,0};
    memcpy(&noise[3],msg+8,8);
    Byte seed[32];
    if(!wire::mac(channel,(Byte*)noise,sizeof noise,seed)) return false;
    br_ssl_engine_inject_entropy(&client.eng,seed,sizeof seed);
    stage=4;
    if(!br_ssl_client_reset(&client,host,0)) return false;
    br_sslio_init(&stream,&client.eng,receive,&fd,send,&fd);
    char hdr[384];
    int n=snprintf(hdr,sizeof hdr,"POST /v1 HTTP/1.1\r\nHost: %s\r\nUser-Agent: BrawlWii/5\r\nAccept-Encoding: identity\r\nConnection: close\r\nContent-Type: application/octet-stream\r\nContent-Length: 64\r\n\r\n",host);
    if(n<=0 || n>=int(sizeof hdr) || br_sslio_write_all(&stream,hdr,n) ||
       br_sslio_write_all(&stream,msg,64) || br_sslio_flush(&stream)) {
        stage=100+br_ssl_engine_last_error(&client.eng); return false;
    }
    stage=5;
    char heads[3073]; unsigned used=0;
    while(used<sizeof heads-1) {
        if(br_sslio_read_all(&stream,heads+used,1)) {stage=200+br_ssl_engine_last_error(&client.eng);return false;}
        if(++used>=4 && !memcmp(heads+used-4,"\r\n\r\n",4)) break;
    }
    heads[used]=0;
    if(used>=sizeof heads-1 || strncmp(heads,"HTTP/1.1 200 ",13)) return false;
    stage=6;
    if(br_sslio_read_all(&stream,reply,20) || memcmp(reply,"BWR1",4) || memcmp(reply+8,msg+8,8)) return false;
    unsigned len=wire::load(reply+16);
    stage=7;
    if(len>wire::Max) return false;
    unsigned last=0;
    const char *item=!memcmp(msg,"BWG3",4)?"Game update":
        !memcmp(msg,"BWL2",4)?"Launcher update":"Wii Check";
    bool show=len && memcmp(msg,"BWM1",4) && memcmp(msg,"BWD2",4);
    if(show) ui::progress(0,len+32,last,item);
    for(unsigned pos=0;pos<len+32;) {
        unsigned part=len+32-pos;
        if(part>32768) part=32768;
        if(br_sslio_read_all(&stream,reply+20+pos,part)) return false;
        pos+=part;
        if(show) ui::progress(pos,len+32,last,item);
    }
    if(!wire::valid(channel,reply,len+20)) return false;
    stage=0;
    return true;
}
static bool pull(bool game,unsigned v) {
    Byte msg[64]={};
    memcpy(msg,game?"BWG3":"BWU2",4); wire::store(msg+4,v);
    uint64_t t=gettime();
    memcpy(msg+8,&t,8);
    return request(msg);
}
}
