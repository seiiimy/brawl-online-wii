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
    scan("missing-config-does-not-exist");
    assert(!strcmp(heading,"Load Method: Unknown"));
    if(argc>1) {
        scan(argv[1]);
        assert(!strcmp(heading,"Load Method: Auto"));
    }
}
