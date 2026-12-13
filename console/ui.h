#pragma once
#include "build/ui_data.h"
namespace ui {
static unsigned int* target;
static int stride,height;
// Four 64-step ramps keep the indexed frame at 300 KiB. Each ramp blends
// a surface color toward white.
enum Surface { Paper=0, Page=64, Panel=128, Mint=192 };
static unsigned char gray[480][640];
struct Yuv { unsigned char y,u,v; };
static Yuv color(int r,int g,int b) {
    return {static_cast<unsigned char>(16+((66*r+129*g+25*b+128)>>8)),
            static_cast<unsigned char>(128+((-38*r-74*g+112*b+128)>>8)),
            static_cast<unsigned char>(128+((112*r-94*g-18*b+128)>>8))};
}
static Yuv palette[61][256];
static void initPalette() {
    static bool ready=false;
    if(ready) return;
    for(int band=0;band<=60;++band) {
        int bases[][3]={{6,36+band,33+band},{6,46+band,42+band},
                         {9,37+band/2,72+band},{4,130+band/2,123+band/2}};
        if(band==60) {
            bases[0][0]=61; bases[0][1]=62; bases[0][2]=82;
        }
        for(int i=0;i<256;++i) {
            int rgb[3];
            for(int c=0;c<3;++c) {
                int start=bases[i/64][c];
                rgb[c]=start+(250-start)*(i%64)/63;
            }
            palette[band][i]=color(rgb[0],rgb[1],rgb[2]);
        }
    }
    ready=true;
}
static Yuv sample(int x,int y) {
    Yuv pixel=palette[y>=420?60:y/7][gray[y][x]];
    if(x>=26 && x<74 && y>=28 && y<76) {
        const auto* p=pixels+((y-28)*192+(x-26)*2)*4;
        auto logo=color(p[0],p[1],p[2]);
        pixel.y+=(int(logo.y)-pixel.y)*p[3]/255;
        pixel.u+=(int(logo.u)-pixel.u)*p[3]/255;
        pixel.v+=(int(logo.v)-pixel.v)*p[3]/255;
    }
    return pixel;
}
static char sources[96],diag[96],pc[100],game[100];
static bool restart=false,refresh=false,usbAutoMiss=false;
static bool verified=false;
static bool consent=false,details=false,allowDetails=false;
static const char *boot="Launcher / loader";
static const char *sdInfo="",*usbInfo="",*loader="",*autoInfo="";
static int percent=-1;
static char report[96];
static const char* savedMethod="Load Method: Unknown";
static const char* guardHint=nullptr;
static const char *controls=nullptr,*context=nullptr;
static unsigned char custom[190][751];
static bool themed=false;
static const unsigned char* font(char c,bool big) {
    int i=c-32+(big?95:0);
    return themed?custom[i]:glyphs[i];
}
static void box(int x,int y,int w,int h,int color) {
    for(int j=y;j<y+h && j<480;j++) memset(gray[j]+x,color,w);
}
static int widthOf(const char* text,bool big) {
    int width=0;
    for(;*text;++text) if(*text>=32 && *text<=126) width+=font(*text,big)[0];
    return width;
}
static void line(int x,int y,const char* s,int fg=233,bool big=false,int right=615) {
    // Keep all actions inside the safe area, including wide custom fonts.
    if(big && widthOf(s,true)>right-x) big=false;
    int width=widthOf(s,big);
    if(width<=0 || x>=right) return;
    int fit=width>right-x?right-x:width;
    int start=x,advance=0;
    for(;*s && x<right;s++) {
        if(*s<32 || *s>126) continue;
        const auto* g=font(*s,big);
        int columns=fit==width?25:(25*fit+width-1)/width;
        for(int j=0;j<30 && y+j<480;j++) for(int i=0;i<columns && x+i<right;i++) {
            int src=fit==width?i:i*width/fit;
            int alpha=g[1+j*25+src];
            if(!alpha) continue;
            auto& p=gray[y+j][x+i];
            int ink=(p&192)+fg/4;
            p=p+(ink-p)*alpha/255;
        }
        advance+=g[0];
        x=start+(advance*fit)/width;
    }
}
static void frame(int x,int y,int w,int h,bool selected=false) {
    int base=selected?Mint:Panel;
    box(x,y,w,h,Panel);
    box(x+1,y+1,w-2,h-2,base+(selected?32:18));
    box(x+2,y+2,w-4,h-4,base);
    if(selected) box(x+1,y+2,4,h-4,Mint+51);
}
static void draw(const char* action,bool done=false) {
    initPalette();
    memset(gray,Page,sizeof gray);
    box(0,0,170,420,Paper);
    line(25,83,"Brawl Online",233,!themed,155);
    char version[26];
    snprintf(version,sizeof version,"Wii Check %u",Build);
    line(25,114,version,184,false,155);
    frame(18,155,136,40,true);
    line(31,165,details?"Details":"Setup",252,false,155);
    if(done && refresh) {
        line(25,226,"Check now",233,false,155);
        line(25,248,"Press - or L",233,false,155);
    }
    line(25,287,"Auto updates",220,false,155);
    line(25,309,"On launch",178,false,155);
    line(25,344,"Tester reports",220,false,155);
    line(25,366,consent?"On":"Off",178,false,155);
    line(188,27,"Project+   /   Wii",233,true);
    line(188,59,!done?"Keep the SD inserted until the check finishes.":
        context?context:restart?"Update installed. Restart Wii Check.":
        guardHint?guardHint:verified?"Project+ update prompt? Choose No.":
        "Read the results below.",205);
    const char* names[]={done && sources[0]?savedMethod:"Rollback timing","Update service","Game update"};
    const char* messages[]={done && sources[0]?sources:diag,pc,game};
    if(done && allowDetails) line(25,198,details?"B   Back":"1 / X   Details",220,false,155);
    if(details) {
        box(180,20,460,72,Page);
        line(188,27,"Before Play",233,true);
        line(188,59,"Local checks only. Game launch untested.",205);
        names[0]="SD image"; names[1]="USB image"; names[2]=boot;
        messages[0]=sdInfo; messages[1]=usbInfo; messages[2]=loader;
    }
    for(int k=0;k<3;k++) {
        int y=93+71*k;
        frame(186,y,428,64);
        line(201,y+8,names[k],182);
        line(201,y+31,messages[k][0]?messages[k]:done?"Not checked":"Waiting");
    }
    frame(186,311,428,44,done);
    line(201,322,action,252,false,600);
    if(percent>=0) {
        box(190,365,420,9,Panel);
        box(190,365,420*percent/100,9,Mint);
        line(188,383,"Keep power on and SD inserted.",206);
    } else if(details) {
        line(188,365,"B   Back      HOME / START   Exit",206);
        line(188,389,savedMethod,215);
    } else {
        line(188,365,done?(controls?controls:"HOME / START   Exit"):"Please wait. Keep power on.",206);
        if(done && report[0]) line(188,389,report,215);
        else if(done && usbAutoMiss) line(188,389,"Auto may miss USB. Try USB mode.",215);
        else if(done && verified) line(188,389,"Wiimmfi prompt? Choose No. Send a photo.",215);
    }
    box(0,420,640,60,Paper);
    box(0,420,640,1,Paper+34);
    line(25,431,"Brawl Online by sarahkittyy",225,false,306);
    line(322,431,"Wii port by Hero88go and Seimy",225);
    // YUYV 4:2:2 shares U and V across two adjacent pixels. Use both
    // colors for the pair so high-contrast glyphs do not get colored edges.
    if(!target || stride<=0 || height<=0 || (stride&1)) return;
    for(int y=0;y<height;y++) {
        int sy=y*480/height;
        for(int x=0;x<stride;x+=2) {
            auto a=sample(x*640/stride,sy),b=sample((x+1)*640/stride,sy);
            unsigned u=(a.u+b.u+1)/2,v=(a.v+b.v+1)/2;
            target[(y*stride+x)/2]=(unsigned(a.y)<<24)|(u<<16)|(unsigned(b.y)<<8)|v;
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
