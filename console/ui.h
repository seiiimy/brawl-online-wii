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
    if(x>=40 && x<88 && y>=28 && y<76) {
        const auto* p=pixels+((y-28)*192+(x-40)*2)*4;
        auto logo=color(p[0],p[1],p[2]);
        pixel.y+=(int(logo.y)-pixel.y)*p[3]/255;
        pixel.u+=(int(logo.u)-pixel.u)*p[3]/255;
        pixel.v+=(int(logo.v)-pixel.v)*p[3]/255;
    }
    return pixel;
}
static char sources[96],diag[96],pc[100],game[100],startInfo[100];
static bool restart=false,refresh=false,usbAutoMiss=false;
static bool verified=false,homebrewWarning=false;
static bool consent=false,details=false,allowDetails=false;
static const char *boot="Launcher / loader";
static const char *sdInfo="",*usbInfo="",*loader="",*autoInfo="";
enum PageId { Play, Sources, Summary, Retry, Reports, Menus, SdTest, UsbTest, Exit, PageCount };
struct Navigation {
    int focus=Play;
    bool enabled[PageCount]={false,false,true};
    bool visible=false,reports=false;
    int reportRow=0;
    void move(int direction) {
        do {focus=(focus+direction+PageCount)%PageCount;} while(!enabled[focus]);
    }
};
static Navigation nav;
static bool choosing=false;
static int sourceRow=0;
static const char *imageChoice="Auto",*packChoice="Auto";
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
static void rounded(int x,int y,int w,int h,int color) {
    const int corner[]={7,5,3,2,2,1,1,0};
    for(int j=0;j<h;j++) {
        int d=j<h-1-j?j:h-1-j;
        int pad=d<8?corner[d]:0;
        if(w>pad*2) box(x+pad,y+j,w-2*pad,1,color);
    }
}
static void centre(int y,const char *s,int fg=240,bool big=false) {
    if(big && widthOf(s,true)>550) big=false;
    int x=(640-widthOf(s,big))/2;
    line(x<45?45:x,y,s,fg,big,595);
}
static void row(int y,const char *title,const char *hint,bool focus,bool compact=false) {
    int h=compact?40:50;
    rounded(40,y,560,h,focus?Mint+25:Panel+1);
    if(focus) rounded(42,y+2,556,h-4,Mint);
    if(compact) {
        line(58,y+9,title,250,false,250);
        line(257,y+9,hint,focus?242:190,false,576);
    } else {
        line(58,y+1,title,252,true,570);
        line(58,y+26,hint,focus?236:185,false,576);
    }
    if(focus) line(578,y+(h-21)/2,">",252,false,596);
}
static void draw(const char* action,bool done=false) {
    initPalette();
    memset(gray,Page,sizeof gray);
    char version[40];
#if defined(START_TEST) && defined(MANUAL_START)
    snprintf(version,sizeof version,"v%u LAB",Build);
#else
    snprintf(version,sizeof version,"v%u",Build);
#endif
    line(102,20,"Brawl Online",252,true,425);
    line(103,52,"Project+   /   Wii",197,false,410);
    int vx=600-widthOf(version,false);
    line(vx<428?428:vx,36,version,238,false,600);
    box(40,88,560,2,Mint+16);
    const char *footer="Please wait. Keep power on and SD inserted.";
    if(percent>=0) {
        bool complete=percent==100;
        centre(113,download?download:"Menu files",245,true);
        char pct[12],size[64];
        snprintf(pct,sizeof pct,"%d%%",percent);
        if(download) snprintf(size,sizeof size,"%u / %u KiB",
            receivedBytes==totalBytes?(totalBytes+1023)/1024:receivedBytes/1024,(totalBytes+1023)/1024);
        int width=widthOf(pct,true);
        int left=320-width;
        line(left,157,pct,252,true,580);
        for(int j=29;j>=0;j--) {
            unsigned char tmp[130];
            int n=width+20;
            memcpy(tmp,gray[157+j]+left,n);
            for(int i=0;i<n;i++) {
                int x=left+i*2,y=157+j*2;
                gray[y][x]=gray[y][x+1]=gray[y+1][x]=gray[y+1][x+1]=tmp[i];
            }
        }
        rounded(84,229,472,20,Panel+6);
        int fill=472*percent/100;
        if(fill) rounded(84,229,fill,20,Mint+14);
        centre(262,download?size:game);
        centre(315,installing?"Installing verified Brawl Online for Wii...":complete?"Verifying download...":"Downloading...",244,true);
        if(!installing) centre(357,"Files are checked before installation.",192);
    } else if(!done) {
        centre(207,action,250,true);
    } else if(choosing) {
        centre(107,"Play sources",248,true);
        row(154,"Brawl image",imageChoice,sourceRow==0);
        row(214,"Project+ loader and files",packChoice,sourceRow==1);
        centre(291,sources,222);
        centre(328,action,247);
        centre(378,"Auto prefers USB Brawl and the active Project+.",200);
        footer="Up/Down  Row    Left/Right  Change    A Save    B Back";
    } else if(nav.visible) {
        // One title and one hint per PageId row. v23-v28 had seven titles for eight rows:
        // drawing Exit read past the array (DSI in ui::line, DAR 4147DFDE on a real Wii).
        static const char *const titles[]={"Start","Sources","Game info","Updates","Reports","Menu files","SD test","USB Play","Exit"};
        static const char *const hints[]={"A   Start Brawl Online","A   Choose Brawl and Project+","A   View launcher and drive details","A   Check for updates now",
            "A   Choose what to share","A   Check for missing menu files",
            "A   Add a separate SD test app","A   Review USB Play setup","A   Return to Homebrew Channel"};
        static_assert(sizeof titles/sizeof *titles==PageCount,"one title per row");
        static_assert(sizeof hints/sizeof *hints==PageCount,"one hint per row");
        box(0,90,183,330,Paper);
        int y=105;
        for(int i=0;i<PageCount;++i) if(nav.enabled[i]) {
            if(i==nav.focus) {
                box(29,y,146,37,Mint);
                box(29,y,4,37,Mint+35);
            }
            line(42,y+7,titles[i],i==nav.focus?252:212,false,169);
            y+=43;
        }
        auto card=[](int y,const char* title,const char* value) {
            box(197,y,403,69,Panel+3);
            box(199,y+2,399,65,Panel);
            line(211,y+7,title,202,false,585);
            line(211,y+33,value,252,false,585);
        };
        card(103,savedMethod,sources[0]?sources:"Drive information unavailable");
        card(181,"Wii updates",pc[0]?pc:"Not checked");
        if(nav.focus==Play) card(259,"Brawl Online",startInfo);
        else if(!verified || nav.focus==Menus) card(259,"Game files",game[0]?game:"Not checked");
        else card(259,boot,loader[0]?loader:game);
        box(197,339,403,38,Mint);
        line(211,347,hints[nav.focus],252,false,587);
        const char* status=report[0]?report:homebrewWarning?"Homebrew label pending. Check SD space and files.":
            nav.focus==UsbTest?"Experimental. Uses the original loader on SD.":
            usbAutoMiss?"Auto may miss USB. Try USB mode.":action;
        line(198,389,status,232,false,600);
        footer="Up / Down   Move       A   Select       HOME / START   Exit";
    } else if(nav.reports) {
        centre(105,"Reports",248,true);
        row(150,"Tester reports",consent?"On   /   Select to stop":"Off   /   Select to enable and send",nav.reportRow==0);
        row(207,"Report a problem","Send one issue report",nav.reportRow==1);
        centre(344,context?context:"Reports are optional.",210);
        footer="Up / Down   Move       A   Select       B   Back";
    } else if(details) {
        centre(101,savedMethod,242,true);
        row(138,"SD",sdInfo,false);
        row(194,"USB",usbInfo,false);
        row(250,boot,loader,false);
        centre(318,action,250);
        centre(350,guardHint?guardHint:"Local files only. Game launch untested.",202);
        centre(377,sources,196);
        centre(405,"Brawl Online by sarahkittyy    /    Wii port by Hero88go and Seimy",188);
        footer="Up/Down USB apps     B Back";
    } else {
        centre(111,restart?"Update installed":context?context:"Brawl Online for Wii",245,true);
        row(162,"Updates",pc[0]?pc:"Not checked",false);
        row(218,"Game files",game[0]?game:"Not checked",false);
        rounded(40,294,560,52,Mint);
        centre(309,action,252);
        centre(362,report[0]?report:guardHint?guardHint:"",212);
        footer=controls?controls:"HOME / START   Exit";
    }
    box(0,434,640,46,Paper);
    box(0,434,640,1,Mint+5);
    centre(441,footer,227);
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
static void progress(unsigned received,unsigned total,unsigned &last,const char *item="Brawl Online for Wii") {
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
    download="Brawl Online for Wii";
    draw("Installing...");
    download=nullptr;
    percent=-1;
    installing=false;
}
static void note(bool isGame,const char* text) {
    snprintf(isGame?game:pc,100,"%s",text);
}
}
