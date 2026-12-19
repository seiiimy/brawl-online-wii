"""Run from this directory after compiling ram50.elf. Optional v38 loader input is read-only."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from elftools.elf.elffile import ELFFile
import json, struct, sys

if not __debug__:
    raise RuntimeError("Run without -O")

root = "apps/bo-ramtest-50/"
with ZipFile("R50-LAB.zip") as z:
    assert sorted(z.namelist()) == sorted(root + name for name in (
        "boot.dol", "RSBE01.GCT", "gc.txt", "meta.xml", "icon.png", "launcher/loader.cfg"))
    assert z.testzip() is None
    boot = z.read(root + "boot.dol")
    gct = z.read(root + "RSBE01.GCT")
    cfg = z.read(root + "gc.txt")
    assert b"-codespath=usb:/apps/bo-ramtest-50" in z.read(root + "meta.xml")
assert sha256(boot).hexdigest() == "65068db68f2053c2baec4086a684199e052306e7f6306a0a8a05171de8ed40f9"
assert sha256(gct).hexdigest() == "a5001f88084401179605e967db031dea0dcea2c3f45d1624f68da2da38294c00"
with open("ram50.elf", "rb") as f:
    elf = ELFFile(f)
    a, b = [elf.get_section_by_name(x).data() for x in (".blobA", ".blobB")]
    symbols = elf.get_section_by_name(".symtab")
    table = b"".join(struct.pack(">I", symbols.get_symbol_by_name("drv_"+name)[0].entry.st_value)
                     for name in "init finalize mount unmount format read write info".split())
assert (len(a),len(b)) == (1664,1120)
assert len(gct) == 105160 and gct[102376:] == a+b
assert gct[102104:102376].count(struct.pack(">II",0x38a00000+len(b)//4,0x48000031)) == 1
expected = cfg[:258]
for addr, data in [(0x803ee1a0,a), (0x803ee9a0,b), (0x8041f3b8,table)]:
    for i,(word,) in enumerate(struct.iter_unpack(">I",data)):
        expected += f"poke({addr+4*i:08X}, {word:08X})\r\n".encode()
assert cfg == expected + bytes(1)
if len(sys.argv) > 1:
    delta = json.loads(Path("loader-delta.json").read_text())
    original = Path(sys.argv[1]).read_bytes()
    assert sha256(original).hexdigest() == delta["input"]
    for version, item in delta["versions"].items():
        result = bytearray(original)
        for offset, hexdata in item["changes"]:
            data = bytes.fromhex(hexdata)
            result[offset:offset+len(data)] = data
        assert sha256(result).hexdigest() == item["output"]
        if version == "50":
            assert result == boot
        print("Verified delta", version)
Path("lab50.gct").write_bytes(gct)
print("Verified R50 standalone boot, driver, gc.txt and GCT")
