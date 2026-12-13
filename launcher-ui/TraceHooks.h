#pragma once
#define PLAY_TRACE_LAUNCHER
#include "play_trace.h"
#include <time.h>
#include <strings.h>
#ifndef PLAY_TRACE_HOST
#include <ogc/lwp_watchdog.h>
#endif
namespace playtrace {
static FILE* loader;
static bool visited;
static uint64_t attempt() {
    // Mix clocks into a per-attempt receipt, without reading device identifiers.
    uint64_t x=gettime() ^ (uint64_t(time(nullptr))<<32);
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
static void onMenu() {
    int saved=errno;
    if(!visited) {visited=true;start(Menu,attempt());}
    errno=saved;
}
static void onPlay() {
    int saved=errno;
    if(last==Menu) mark(Play);
    else start(Play,attempt());
    errno=saved;
}
static void leaving() {
    int saved=errno;
    if(last==Play) mark(LeavingMenu);
    errno=saved;
}
}
// Diagnostic build only. Never take the network online from a Play callback.
extern "C" {
FILE* __real_fopen(const char*,const char*);
size_t __real_fread(void*,size_t,size_t,FILE*);
int __real_fclose(FILE*);
FILE* __wrap_fopen(const char* file,const char* mode) {
    using namespace playtrace;
    const char* tail=strrchr(file,'/');
    if((last!=Play && last!=LeavingMenu) || *mode!='r' ||
       strcasecmp(tail?tail+1:file,"loader.dol")) return __real_fopen(file,mode);
    int saved=errno;
    mark(OpeningLoader);
    errno=saved;
    loader=__real_fopen(file,mode);
    saved=errno;
    if(!loader) mark(OpenFailed);
    errno=saved;
    return loader;
}
size_t __wrap_fread(void* data,size_t size,size_t count,FILE* stream) {
    size_t n=__real_fread(data,size,count,stream);
    if(stream==playtrace::loader && size && count) {
        int saved=errno;
        // BootHomebrew expects exactly the measured file length, even at EOF.
        if(n!=count || ferror(stream)) playtrace::mark(playtrace::ReadFailed);
        else if(n) playtrace::mark(playtrace::ReadData);
        errno=saved;
    }
    return n;
}
int __wrap_fclose(FILE* stream) {
    if(stream==playtrace::loader) playtrace::loader=nullptr;
    return __real_fclose(stream);
}
}
