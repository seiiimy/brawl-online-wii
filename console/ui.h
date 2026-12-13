#pragma once
#include "build/ui_data.h"
namespace ui {
static unsigned int* target;
static int stride,height;
static unsigned char gray[480][640];
static char sources[96],diag[96],pc[100],game[100];
static bool restart=false,refresh=false,usbAutoMiss=false;
static bool verified=false,showScan=false;
static bool consent=false,details=false,allowDetails=false;
static const char *sdInfo="",*usbInfo="",*loader="",*autoInfo="";
static int percent=-1;
static char report[96];
static const char* savedMethod="Load Method: Unknown";
static const char* guardHint=nullptr;
static unsigned char custom[190][751];
static bool themed=false;
static const unsigned char* font(char c,bool big) {
    int i=c-32+(big?95:0);
    return themed?custom[i]:glyphs[i];
}
static void box(int x,int y,int w,int h,int color) {
    for(int j=y;j<y+h && j<480;j++) memset(gray[j]+x,color,w);
}
static void line(int x,int y,const char* s,int fg=233,bool big=false) {
    for(;*s && x<635;s++) {
        if(*s<32 || *s>126) continue;
        const auto* g=font(*s,big);
        for(int j=0;j<30 && y+j<480;j++) for(int i=0;i<25 && x+i<640;i++) {
            auto& p=gray[y+j][x+i];
            p=p+(fg-p)*int(g[1+j*25+i])/255;
        }
        x+=g[0];
    }
}
static void draw(const char* action,bool done=false) {
    memset(gray,38,sizeof gray);
    box(0,0,170,420,31);
    line(25,83,"Brawl Online",233,!themed);
    char version[26];
    snprintf(version,sizeof version,"Wii Check %u",Build);
    line(25,114,version,184);
    box(16,155,138,40,10);
    box(18,157,134,36,115);
    box(20,159,130,32,75);
    box(20,159,3,32,215);
    line(31,165,"Wii updates");
    if(done && refresh) {
        line(25,226,"Check now",233);
        line(25,248,"Press - or L",233);
    }
    line(25,287,"Auto updates",220);
    line(25,309,"On launch",178);
    line(25,344,"Tester reports",220);
    line(25,366,consent?"On":"Off",178);
    line(188,27,done && sources[0]?savedMethod:"Project+   /   Wii",233,true);
    line(188,59,done && guardHint?guardHint:done && verified?"Project+ update prompt? Choose No.":"Keep the SD inserted until the check finishes.",205);
    const char* names[]={done && sources[0]?"1. Find Brawl":"Rollback timing","2. Check for updates","3. Verify game"};
    const char* messages[]={done && sources[0]?sources:diag,pc,game};
    if(done && allowDetails) line(25,198,details?"B   Back":"1 / X   Details",220);
    if(details) {
        box(180,20,460,72,38);
        line(188,27,"Before Play",233,true);
        line(188,59,"Local checks only. Game launch untested.",205);
        names[0]="SD image"; names[1]="USB image"; names[2]="Launcher / loader";
        messages[0]=sdInfo; messages[1]=usbInfo; messages[2]=loader;
    }
    for(int k=0;k<3;k++) {
        int y=93+71*k;
        box(186,y,430,64,10);
        box(188,y+2,426,60,80);
        box(189,y+3,424,58,31);
        line(201,y+8,names[k],182);
        line(201,y+31,messages[k][0]?messages[k]:"Waiting");
    }
    box(186,311,430,44,10);
    box(188,313,426,40,145);
    box(190,315,422,36,done?100:58);
    line(201,322,action,244);
    if(percent>=0) {
        box(190,365,420,9,75);
        box(190,365,420*percent/100,9,220);
        line(188,383,"Keep power on and SD inserted.",206);
    } else if(details) {
        line(188,365,"B   Back      HOME / START   Exit",206);
        line(188,389,savedMethod,215);
    } else {
        line(188,365,done?(showScan && !report[0]?"HOME/START Exit   B Reports   2/Y Menus":"HOME / START   Exit       B   Report options"):"Please wait. Keep power on.",206);
        if(report[0]) line(188,389,report,215);
        else if(done && usbAutoMiss) line(188,389,"Auto may miss USB. Try USB mode.",215);
        else if(done && verified) line(188,389,"Wiimmfi prompt? Choose No. Send a photo.",215);
    }
    box(0,420,640,60,31);
    box(0,420,640,1,87);
    line(25,431,"Brawl Online by sarahkittyy",214);
    line(322,431,"Wii port by Hero88go and Seimy",214);
    for(int y=0;y<height;y++) {
        int sy=y*480/height;
        unsigned int word=0;
        for(int x=0;x<stride;x++) {
            int sx=x*640/stride;
            int lum=16+(gray[sy][sx]*219)/255, chroma=128;
            if(sy<420 && gray[sy][sx]<160) {
                int p=gray[sy][sx];
                int r=p/4,g=p*6/5,b=(sx>184 && sy>=93 && sy<304)?p*3/2:p;
                if(sx>184 && sy>=93 && sy<304) g=p;
                lum=16+((66*r+129*g+25*b+128)>>8);
                chroma+=((x&1?(112*r-94*g-18*b):(-38*r-74*g+112*b))>>8);
            }
            if(sx>=26 && sx<74 && sy>=28 && sy<76) {
                const auto* p=pixels+((sy-28)*192+(sx-26)*2)*4;
                int r=p[0],g=p[1],b=p[2];
                int alpha=p[3];
                lum+=((16+((66*r+129*g+25*b+128)>>8))-lum)*alpha/255;
                chroma+=((x&1?(112*r-94*g-18*b):(-38*r-74*g+112*b))>>8)*alpha/255;
            }
            unsigned half=(unsigned(lum)<<8)|unsigned(chroma);
            if(!(x&1)) word=half<<16;
            else target[(y*stride+x)/2]=word|half;
        }
    }
    DCFlushRange(target,stride*height*2);
}
// Limit redraws on slower consoles. Count bytes received, including the envelope.
static void progress(unsigned received,unsigned total,unsigned &last) {
    if(!total || received>total) return;
    unsigned value=unsigned(100ull*received/total);
    if(value<100 && value<last+10) return;
    last=value;
    percent=int(value);
    char action[64];
    snprintf(action,sizeof action,"Download %u%%   %u / %u KB",value,
             (received+1023)/1024,(total+1023)/1024);
    draw(value==100?"Received. Verifying update...":action);
    percent=-1;
}
static void note(bool isGame,const char* text) {
    snprintf(isGame?game:pc,100,"%s",text);
}
}
