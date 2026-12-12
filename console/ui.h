#pragma once
#include "build/ui_data.h"
namespace ui {
static unsigned int* target;
static int stride,height;
static unsigned char gray[480][640];
static char diag[96],pc[100],game[100];
static bool restart=false;
static void box(int x,int y,int w,int h,int color) {
    for(int j=y;j<y+h && j<480;j++) memset(gray[j]+x,color,w);
}
static void line(int x,int y,const char* s,int fg=233,bool big=false) {
    for(;*s && x<635;s++) {
        if(*s<32 || *s>126) continue;
        const auto* g=glyphs[*s-32+(big?95:0)];
        for(int j=0;j<30 && y+j<480;j++) for(int i=0;i<25 && x+i<640;i++) {
            auto& p=gray[y+j][x+i];
            p=p+(fg-p)*int(g[1+j*25+i])/255;
        }
        x+=g[0];
    }
}
static void draw(const char* action,bool done=false) {
    memset(gray,38,sizeof gray);
    box(0,0,166,480,31);
    line(25,83,"Brawl Online",233,true);
    line(26,117,"Wii Check 4",165);
    box(14,164,138,37,67);
    box(14,164,3,37,217);
    line(27,172,"Setup");
    line(24,324,"Brawl Online by",180);
    line(24,344,"sarahkittyy",210);
    line(24,384,"Wii port by",180);
    line(24,404,"Hero88go and Seimy",210);
    line(185,36,"Project+   /   Wii",233,true);
    line(185,72,"Keep the SD inserted until the check finishes.",190);
    const char* names[]={"Rollback timing","PC connection","Game update"};
    const char* messages[]={diag,pc,game};
    for(int k=0;k<3;k++) {
        int y=110+79*k;
        box(184,y,432,70,31);
        line(198,y+9,names[k],172);
        line(198,y+34,messages[k][0]?messages[k]:"Waiting");
    }
    box(184,360,432,50,done?208:59);
    line(198,374,action,done?31:239);
    line(185,425,done?"HOME or START to exit":"Please wait. Keep this window open on your PC.",185);
    for(int y=0;y<height;y++) {
        int sy=y*480/height;
        unsigned int word=0;
        for(int x=0;x<stride;x++) {
            int sx=x*640/stride;
            int lum=16+(gray[sy][sx]*219)/255, chroma=128;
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
static void note(bool isGame,const char* text) {
    snprintf(isGame?game:pc,100,"%s",text);
}
}
