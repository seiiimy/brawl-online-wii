"""Produce an optional Play candidate from the pinned, guarded launcher source."""
from pathlib import Path
import argparse
import hashlib

GUARDED="0aad3cb56b34b9c5e075031a152a0b3407033f42e2b359a829cf9d9136e8944c"

def read_guarded(path):
    src=path.read_text(encoding="utf8").rstrip()
    if hashlib.sha256(src.encode()).hexdigest()!=GUARDED:
        raise ValueError("Expected a31931d with the repo's console/launcher.patch applied")
    return src

def candidate(src):
    def replace(old,new):
        nonlocal src
        if src.count(old)!=1:
            raise ValueError("Unexpected handoff code: "+old[:52])
        src=src.replace(old,new)
    # On both menu Play and auto boot, BootHomebrew owns the WPAD teardown.
    replace("    WPAD_Shutdown();\n    BootHomebrew(argv);","    BootHomebrew(argv);")
    replace("    if (useWiiPads)\n    {","    if (useWiiPads && eNextScene != SCENE_LAUNCHTITLE)\n    {")
    replace("""    fseek(f, 0, SEEK_END);
    u32 homebrewsize = ftell(f);
    fseek(f, 0, SEEK_SET);

    if (homebrewsize == 0) {""","""    // IsDollZ reads offset 0x100. The booter starts 16 MiB above the payload.
    long measured = fseek(f, 0, SEEK_END) == 0 ? ftell(f) : -1;
    if (measured <= 0x100 || measured > 0x1000000 || fseek(f, 0, SEEK_SET) != 0) {""")
    replace("    size_t read = fread(EXECUTE_ADDR,", "    u32 homebrewsize = (u32)measured;\n    size_t read = fread(EXECUTE_ADDR,")
    # The reload frees USB handles. A disc launch must not depend on it.
    # Use the actual Auto selection without rescanning after unmount.
    replace("    if (!IsDollZ(EXECUTE_ADDR)) {", """    bool usbBoot = loadMethod == LOAD_USB;
    if (!IsDollZ(EXECUTE_ADDR)) {""")
    replace("if (IsUSBMounted()) {","if (IsUSBMounted()) {\n                    usbBoot = true;")
    replace("    IOS_ReloadIOS(IOS_GetVersion());","""    if (usbBoot) {
        int ios = IOS_GetVersion();
        if (ios <= 0 || IOS_ReloadIOS(ios) < 0) {
            SYS_ResetSystem(SYS_RETURNTOMENU, 0, 0);
            return -1;
        }
    }""")
    # Menu teardown already releases textures. Auto boot never loaded them.
    start=src.index("int BootHomebrew(")
    end=src.index("int main(int argc",start)
    body=src[start:end].replace("        if (useDefaultTextures) { unloadTextures(); }\n","")
    return src[:start]+body+src[end:]+"\n"

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path,help="New standalone main.cpp outside the input tree")
    args=parser.parse_args()
    data=candidate(read_guarded(args.source))
    with args.output.open("x",encoding="utf8",newline="\n") as f:
        f.write(data)
