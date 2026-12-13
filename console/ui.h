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
enum PageId { Summary, Devices, Retry, Reports, Menus, PageCount };
struct Navigation {
    int focus=Summary;
    bool enabled[PageCount]={true};
    bool visible=false,reports=false,quickDetails=false;
    void move(int direction) {
        do {focus=(focus+direction+PageCount)%PageCount;} while(!enabled[focus]);
    }
};
static Navigation nav;
static int percent=-1;
static const char* download=nullptr;
static bool installing=false;
static unsigned receivedBytes,totalBytes;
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
    const char *rows[]={"Overview","Details","Check now","Reports","Menu files"};
    const char *tips[]={"","A   View SD, USB and launcher","A   Check for updates again",
        "A   Open report settings","A   Scan optional menu files"};
    bool browsing=done && nav.visible;
    if(browsing) {
        int y=148;
        for(int i=0;i<PageCount;i++) {
            if(!nav.enabled[i]) continue;
            if(i==nav.focus) frame(18,y,138,39,true);
            line(31,y+9,rows[i],i==nav.focus?252:219,false,150);
            y+=44;
        }
        line(25,380,"Up / Down",207,false,154);
    } else {
        frame(18,155,138,40,true);
        line(31,165,percent>=0?"Download":details?"Details":nav.reports?"Reports":
             done?"Overview":"Wii Check",252,false,150);
        if(done && refresh && !details && !nav.reports) line(25,219,"- / L   Retry",222,false,155);
        line(25,323,"Auto updates",215,false,155);
        line(25,348,"On launch",180,false,155);
    }
    if(percent>=0) {
        bool complete=percent==100;
        line(188,30,download?download:"Menu files",246,true);
        line(188,63,installing?"Installing verified Wii Check...":complete?"Download complete. Checking data...":"Downloading to Wii",204);
        frame(186,108,428,184);
        char pct[12],size[64];
        snprintf(pct,sizeof pct,"%d%%",percent);
        if(download) snprintf(size,sizeof size,"%u / %u KiB",
            receivedBytes==totalBytes?(totalBytes+1023)/1024:receivedBytes/1024,(totalBytes+1023)/1024);
        // Render a double-size percentage using the installed theme.
        int width=widthOf(pct,true);
        int left=400-width;
        line(left,126,pct,252,true,600);
        for(int j=29;j>=0;j--) {
            unsigned char tmp[190];
            int n=width+20;
            memcpy(tmp,gray[126+j]+left,n);
            for(int i=0;i<n;i++) {
                int x=left+i*2,y=126+j*2;
                gray[y][x]=gray[y][x+1]=gray[y+1][x]=gray[y+1][x+1]=tmp[i];
            }
        }
        box(208,202,384,16,Panel+12);
        box(208,202,384*percent/100,16,Mint+12);
        const char *amount=download?size:game;
        int x=400-widthOf(amount,false)/2;
        line(x<203?203:x,239,amount,240,false,596);
        const char *steps[]={"Download","Verify","Install"};
        for(int i=0;i<3;i++) {
            int x=186+i*146;
            bool active=i==(installing?2:complete?1:0);
            box(x,318,136,4,active?Mint+18:Panel+13);
            line(x+9,332,steps[i],active?252:180,false,x+135);
        }
        line(188,382,"Keep the Wii on and the SD inserted.",230);
    } else if(!done) {
        line(188,34,"Project+   /   Wii",240,true);
        frame(186,139,428,128);
        line(205,168,action,250,true,595);
        line(205,210,"Keep the Wii on and the SD inserted.",211,false,595);
    } else {
        bool reports=nav.reports;
        bool focus=browsing && nav.focus!=Summary;
        line(188,27,details?"Before Play":reports?"Reports":"Project+   /   Wii",242,true);
        line(188,58,details?"Local checks only. Game launch untested.":
            context?context:restart?"Update installed. Restart Wii Check.":
            guardHint?guardHint:verified?"Auto updates on launch":"Check the results below.",207);
        const char* names[]={sources[0]?savedMethod:"Rollback timing","Updates","Game files"};
        const char* messages[]={sources[0]?sources:diag,pc,game};
        if(details) {
            names[0]="SD image"; names[1]="USB image"; names[2]=boot;
            messages[0]=sdInfo; messages[1]=usbInfo; messages[2]=loader;
        } else if(reports) {
            names[0]="Tester reports"; names[1]="Play diagnostics"; names[2]="Report a problem";
            messages[0]=consent?"A   Turn off automatic reports":"A   Enable and send a report";
            messages[1]=report; messages[2]="1 / X   Send one issue report";
        }
        for(int k=0;k<3;k++) {
            int y=93+71*k;
            frame(186,y,428,64);
            line(201,y+8,names[k],190,false,600);
            line(201,y+31,messages[k][0]?messages[k]:"Not checked",245,false,600);
        }
        frame(186,311,428,44,!focus);
        line(201,322,reports?"B   Back":focus?tips[nav.focus]:action,252,false,600);
        line(188,365,details || focus?"B   Back      HOME / START   Exit":
            reports?"HOME / START   Exit":browsing?(nav.quickDetails?"A   Details      HOME / START   Exit":"HOME / START   Exit"):
            controls?controls:"HOME / START   Exit",221);
        if(details) line(188,389,savedMethod,215);
        else if(!reports && report[0]) line(188,389,report,213);
        else if(!reports && usbAutoMiss) line(188,389,"Auto may miss USB. Try USB mode.",215);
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
static void progress(unsigned received,unsigned total,unsigned &last,const char *item="Wii Check") {
    if(!total || received>total) return;
    unsigned value=unsigned(100ull*received/total);
    if(received && value<100 && value<last+5) return;
    last=value;
    percent=int(value);
    download=item;
    receivedBytes=received;
    totalBytes=total;
    draw("Downloading...");
    download=nullptr;
    percent=-1;
}
static inline void installScreen() {
    installing=true;
    percent=100;
    download="Wii Check";
    draw("Installing...");
    download=nullptr;
    percent=-1;
    installing=false;
}
static void note(bool isGame,const char* text) {
    snprintf(isGame?game:pc,100,"%s",text);
}
}
