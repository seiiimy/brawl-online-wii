#include "load_method.h"
#include <cassert>
#include <string>
using namespace loadmethod;
static Mode config(std::string body) {
    return parse(("<root><launcher><config>"+body+"</config></launcher></root>").c_str());
}
int main(int argc,char** argv) {
    std::string usb="<global><loadMethod>USB</loadMethod></global>";
    std::string disc="<wii><loadMethod>disc</loadMethod></wii>";
    assert(config(usb+"<wii/>")==USB);
    assert(config(usb+disc)==Disc);
    assert(config(disc+usb)==Disc);
    assert(config("<global/><dolphin><loadMethod>usb</loadMethod></dolphin>")==Auto);
    assert(config("<!--"+disc+"-->"+usb)==USB);
    assert(config(usb+usb)==Unknown);
    assert(config("<global><loadMethod>foo</loadMethod></global>")==Unknown);
    assert(config("<wii>")==Unknown);
    assert(config("<global></wii>")==Unknown);
    assert(config("<!DOCTYPE x><wii/>")==Unknown);
    assert(parse("")==Unknown);
    assert(parse("\xef\xbb\xbf<root><launcher><config><wii><loadMethod>USB</loadMethod></wii></config></launcher></root>")==USB);
    assert(parse("\xef\xbb")==Unknown);
    assert(config("<wii><loadMethod>auto</loadMethod><loadMethod>usb</loadMethod></wii>")==Unknown);
    assert(config("<global/><wii><loadMethod>uSb</loadMethod></wii>")==USB);
    assert(config("<global/><wii><loadMethod> usb </loadMethod></wii>")==Unknown);
    assert(scan("missing-config-does-not-exist")==Unknown);
    for(Mode m:{Auto,Disc,USB,Unknown}) {
        assert(suggestUsb(m,1,1,false,false)==(m==Auto));
        assert(!suggestUsb(m,1,1,false,true));
        assert(!suggestUsb(m,1,1,true,false));
        assert(!suggestUsb(m,2,2,false,false));
        assert(!suggestUsb(m,1,0,false,false));
        assert((strstr(guidance(m,1,1,false,false),"Try USB")!=nullptr)==(m==Auto));
    }
    assert(strstr(guidance(Auto,1,1,false,false,true),"another"));
    assert(strstr(guidance(USB,0,0,true,false,false,true),"connection"));
    assert(strstr(guidance(USB,1,1,false,false),"USB selected"));
    assert(strstr(guidance(Auto,1,0,false,false),"split parts"));
    assert(!strcmp(heading,"Load Method: Unknown"));
    if(argc>1) {
        scan(argv[1]);
        assert(!strcmp(heading,"Load Method: Auto"));
    }
}
