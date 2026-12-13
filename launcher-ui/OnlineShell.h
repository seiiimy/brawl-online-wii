#pragma once
// Included after GraphicsScene.h. All coordinates are in the active VI viewport.
namespace onlineShell {
// Embedded Wii Check mark
static const GXColor paper={6,36,33,255}, page={6,46,42,255},
    panel={9,54,106,255}, rule={65,113,147,255}, accent={118,245,224,255},
    active={4,143,135,255}, ink={250,252,255,255}, muted={195,225,233,255},
    footer={61,62,82,255};

inline void fill(float x,float y,float w,float h,GXColor c) {
    drawBox(x,y,w,h,c.r,c.g,c.b,c.a);
}

inline void plate(int x,int y,int w,int h,bool focus=false) {
    fill(x,y,w,h,panel);
    fill(x+1,y+1,w-2,h-2,focus?accent:rule);
    fill(x+2,y+2,w-4,h-4,focus?active:panel);
    if (focus) fill(x+1,y+2,4,h-4,ink);
}

inline void label(int x,int y,int space,const wchar_t* value,GXColor color,int size=15) {
    if (!value || !*value || space<12) return;
    ChangeFontSize(size);
    if (!fontSystem[size]) fontSystem[size]=new FreeTypeGX(size);
    FreeTypeGX* face=fontSystem[size];
    wchar_t text[128];
    int n=0;
    while (n<124 && value[n]) { text[n]=value[n]; ++n; }
    text[n]=0;
    if (value[n] || face->getWidth(text)>space) {
        while (n>0) {
            --n;
            text[n]=text[n+1]=text[n+2]=L'.';
            text[n+3]=0;
            if (face->getWidth(text)<=space) break;
        }
        if (!n) return;
    }
    face->drawText(x,y,text,color,FTGX_JUSTIFY_LEFT | FTGX_ALIGN_MIDDLE);
}

struct Shell {
    int width,height,side,x,w;
    Shell(int widthIn,int heightIn):width(widthIn),height(heightIn),
        side(widthIn*28/100),x(side+18),w(widthIn-x-32) {}

    void frame(int selected,bool settings,bool dirty=false,bool reset=false,bool confirm=false,bool failed=false) const {
        for (int y=0;y<height-40;y+=14) {
            int h=height-40-y;
            if (h>14) h=14;
            GXColor left=paper,right=page;
            int step=y*60/(height-40);
            left.g+=step; left.b+=step;
            right.g+=step; right.b+=step;
            fill(0,y,side,h,left);
            fill(side,y,width-side,h,right);
        }
        fill(0,height-40,width,40,footer);
        fill(0,height-40,width,1,muted);
        label(26,height-23,width/2-28,L"Brawl Online by sarahkittyy",ink);
        label(width/2,height-23,width/2-24,L"Wii port by Hero88go and Seimy",ink);
#ifdef ONLINE_SHELL_LOGO
        static GXTexObj logo;
        static bool ready=false;
        if (!ready) {
            DCFlushRange(mark,sizeof mark);
            GX_InitTexObj(&logo,mark,96,96,GX_TF_RGBA8,GX_CLAMP,GX_CLAMP,GX_FALSE);
            ready=true;
        }
        drawTexturedBox(&logo,28,22,48,48,255,255,255,255);
#endif
        label(28,88,side-34,L"Brawl Online",ink,20);
        label(28,111,side-34,L"Project+   /   Wii",muted);
        const wchar_t* items[]={L"Play",L"Wii Check",L"Add-ons",L"Settings",L"Exit"};
        for (int i=0;i<5;++i) {
            int y=133+42*i;
            if (i==selected) plate(22,y,side-32,37,true);
            label(36,y+18,side-48,items[i],ink);
        }
        fill(28,height-102,side-46,1,rule);
        const wchar_t* a=failed?L"A   Retry":confirm?L"A   Reset":reset?L"A   Review":settings?L"A   Change":L"A   Select";
        label(30,height-84,side-38,a,ink);
        label(30,height-61,side-38,failed?L"B   Exit":confirm?L"B   Cancel":settings?(dirty?L"B   Save & back":L"B   Back"):L"B   Go to exit",muted);
        label(x,44,w,settings?L"Settings":L"Project+   /   Wii",ink,24);
        if (settings && dirty && !confirm) label(x+w-110,45,110,L"Unsaved",accent);
        fill(x,72,w,1,rule);
    }

    void saveError() const {
        plate(x,114,w,198);
        label(x+18,150,w-36,L"Could not save settings",ink,20);
        label(x+18,193,w-36,L"Keep the SD card inserted.",ink);
        label(x+18,220,w-36,L"If this repeats, exit and check the card.",muted);
        label(x+18,271,w-36,L"B   Leave settings       A   Retry",accent);
    }

    void confirmReset() const {
        plate(x,114,w,176);
        label(x+18,150,w-36,L"Reset all settings?",ink,20);
        label(x+18,195,w-36,L"This replaces your choices on the SD card.",ink);
        label(x+18,222,w-36,L"Changes take effect immediately.",muted);
        label(x+18,260,w-36,L"B   Cancel          A   Reset to defaults",accent);
    }

    void home(int selected,const wchar_t* method) const {
        frame(selected,false);
        const wchar_t* titles[]={L"Play",L"Wii Check",L"Add-ons",L"Settings",L"Exit"};
        const wchar_t* help[]={L"Requires a US Brawl disc or USB image.",
            L"Exit first, then open Wii Check in Homebrew.",
            L"Manage the add-ons on your SD card.",
            L"Select the load method and video options.",
            L"Leave the Project+ launcher."};
        const wchar_t* actions[]={L"A   Play",L"A   Exit to update",L"A   Manage",L"A   Settings",L"A   Exit"};
        if (selected<0 || selected>4) return;
        plate(x,93,w,64);
        label(x+16,111,w-32,L"Launcher",muted);
        label(x+16,137,w-32,titles[selected],ink,20);
        plate(x,164,w,64);
        label(x+16,182,w-32,L"Load method",muted);
        label(x+16,207,w-32,method,ink,20);
        plate(x,235,w,64);
        label(x+16,253,w-32,L"Before you continue",muted);
        label(x+16,277,w-32,help[selected],ink);
        plate(x,312,w,50,true);
        label(x+16,337,w-32,actions[selected],ink,20);
        fill(x,height-80,w,1,rule);
        label(x,height-60,w,L"Up / Down   Navigate       + / Y   About",muted);
    }

    void row(int index,bool focus,const wchar_t* name,const wchar_t* value) const {
        int y=92+index*50;
        plate(x,y,w,46,focus);
        int split=w/2;
        label(x+12,y+23,split-16,name,ink);
        label(x+split+6,y+23,w-split-14,value,focus?ink:muted);
    }
    void hint(const wchar_t* text,int current,int total) const {
        if (total>0 && current>=0 && current<total) {
            int pages=(total+4)/5;
            for (int i=0;i<pages;++i)
                fill(x+i*24,353,19,4,i==current/5?accent:rule);
        }
        ChangeFontSize(15);
        if (text && fontSystem[15] && fontSystem[15]->getWidth(text)>w) {
            wchar_t first[128]={};
            int split=0;
            for(int i=0;i<126 && text[i];++i) {
                first[i]=text[i];
                if(fontSystem[15]->getWidth(first)>w) break;
                if(first[i]==L' ') split=i;
            }
            if(split) {
                first[split]=0;
                label(x,378,w,first,ink);
                label(x,398,w,text+split+1,ink);
            } else label(x,383,w,text,ink);
        } else label(x,383,w,text,ink);
        label(x,height-60,w,L"Up / Down   Select option",muted);
    }
};
}
