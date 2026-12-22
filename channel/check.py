"""Check geometry assumed by the launcher's direct tiled-texture reader."""
from pathlib import Path
from archive import u8, u8pack, struct
root=Path(__file__).resolve().parent
blob=(root/"banner.u8").read_bytes()
files=u8(blob)
assert u8pack(files)==blob
for name,off,w,h,fmt in [('BannerBack',2016,512,512,4),('Orb',526368,196,196,5),('WadderMain',603264,656,160,5)]:
    tpl=files['arc/timg/'+name+'.tpl']
    assert struct.unpack_from('>HHII',tpl,20)==(h,w,fmt,64)
    assert blob[off:off+2*w*h]==tpl[64:]
    assert str(off) in (root.parent/'console/opening.h').read_text()
assert len(files)==5
# Check displayed pixels including partially transparent glow.
def rows(name,w,h):
    data=files['arc/timg/'+name+'.tpl'][64:]
    return [y for y in range(h) if any(data[2*((y&~3)*w+(x&~3)*4+(y&3)*4+(x&3))]>=16 for x in range(w))]
orb=rows('Orb',196,196)
text=rows('WadderMain',656,160)
for size in range(166,180):
    end=160-size//2+((max(orb)+1)*size+195)//196
    for width in range(504,517):
        height=width*160//656
        start=304-height//2+min(text)*height//160
        assert start-end>=20 and start>60 and 304+height//2<420
print("Launcher texture offsets, formats, animation bounds and spacing passed")
# Looking through IOS's memory must never drop the cache of our own heaps below it (a real Wii stopped on that, v44 to v49).
ios=(root.parent/'console/ios_access.h').read_text()
assert 'DCInvalidateRange' not in ios and 'iosStart(*(volatile u32*)0x80003134)' in ios and 'volatile u32 *w=(volatile u32*)((at&~3u)|0x40000000u)' in ios and 'volatile u8*)((u32)' not in ios and 'iosPatchRangeVia(from,(u8*)0x94000000,pattern,length,offset,value,1)' in ios
main=(root.parent/'console/main.cpp').read_text()
assert main.count('WPAD_Init();')==1 and main.index('wiichannel::ensure();')<main.index('WPAD_Init();')<main.index('new bench::Fixture')
print("IOS memory search starts at IOS and keeps our cache; the Wii Remote starts after the channel install")
