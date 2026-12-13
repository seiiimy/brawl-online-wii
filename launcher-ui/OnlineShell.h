#pragma once
// Included after GraphicsScene.h. All coordinates are in the active VI viewport.
namespace onlineShell {
static const GXColor paper={19,28,40,255}, page={26,38,54,255},
    panel={34,50,68,255}, rule={55,74,92,255}, accent={91,232,198,255},
    active={32,78,83,255}, ink={237,246,250,255}, muted={171,193,211,255};

inline void fill(float x,float y,float w,float h,GXColor c) {
    drawBox(x,y,w,h,c.r,c.g,c.b,c.a);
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
        fill(0,0,width,height,page);
        fill(0,0,side,height,paper);
        fill(side,0,1,height,rule);
        fill(30,34,24,4,accent);
        fill(58,34,6,4,accent);
        label(30,61,side-36,L"Brawl Online",ink,20);
        label(30,86,side-36,L"PROJECT+   /   WII",muted);
        const wchar_t* items[]={L"Play",L"Wii Check",L"Add-ons",L"Settings",L"Exit"};
        for (int i=0;i<5;++i) {
            int y=114+43*i;
            if (i==selected) {
                fill(22,y,side-32,37,active);
                fill(22,y,4,37,accent);
            }
            label(36,y+18,side-48,items[i],i==selected?accent:ink);
        }
        fill(28,height-102,side-46,1,rule);
        const wchar_t* a=failed?L"A   Retry":confirm?L"A   Reset":reset?L"A   Review":settings?L"A   Change":L"A   Select";
        label(30,height-79,side-38,a,ink);
        label(30,height-55,side-38,failed?L"B   Exit":confirm?L"B   Cancel":settings?(dirty?L"B   Save & back":L"B   Back"):L"B   Go to exit",muted);
        label(x,44,w,settings?L"Settings":L"Project+",ink,24);
        if (settings && dirty && !confirm) label(x+w-110,45,110,L"Unsaved",accent);
        fill(x,72,w,1,rule);
    }

    void saveError() const {
        fill(x,114,w,198,panel);
        fill(x,114,4,198,accent);
        label(x+18,150,w-36,L"Could not save settings",ink,20);
        label(x+18,193,w-36,L"Keep the SD card inserted.",ink);
        label(x+18,220,w-36,L"If this repeats, exit and check the card.",muted);
        label(x+18,271,w-36,L"B   Leave settings       A   Retry",accent);
    }

    void confirmReset() const {
        fill(x,114,w,176,panel);
        fill(x,114,4,176,accent);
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
        label(x,103,w,L"LAUNCHER",muted);
        fill(x,127,w,124,panel);
        fill(x,127,4,124,accent);
        // Stepped diamonds echo the selection marker without extra textures.
        int cx=x+w-74;
        for(int i=-11;i<=11;++i) {
            int span=12-(i<0?-i:i);
            fill(cx-4*span,187+4*i,8*span,4,rule);
        }
        fill(cx-29,183,58,12,active);
        fill(cx-6,160,12,58,active);
        fill(cx-24,181,48,10,accent);
        fill(cx-5,162,10,48,accent);
        label(x+18,157,w-144,titles[selected],ink,24);
        label(x+18,192,w-36,L"Load method",muted);
        label(x+18,222,w-36,method,accent,20);
        label(x,280,w,help[selected],ink);
        int button=w*2/3;
        fill(x+w-button,312,button,50,accent);
        label(x+w-button+16,337,button-26,actions[selected],paper,20);
        fill(x,height-80,w,1,rule);
        label(x,height-54,w,L"Up / Down   Navigate       + / Y   About",muted);
    }

    void row(int index,bool focus,const wchar_t* name,const wchar_t* value) const {
        int y=92+index*50;
        fill(x,y,w,46,focus?active:panel);
        if (focus) fill(x,y,4,46,accent);
        int split=w/2;
        label(x+12,y+23,split-16,name,ink);
        label(x+split+6,y+23,w-split-14,value,focus?accent:muted);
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
        label(x,height-51,w,L"Up / Down   Select option",muted);
    }
};
}
