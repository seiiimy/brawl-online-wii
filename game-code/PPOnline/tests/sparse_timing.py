"""Run the independent PowerPC timing probe on a disposable Dolphin profile."""
from pathlib import Path
import os
import struct
import subprocess
import sys
import tempfile
import time

root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/"harness"))
from ppharness.client import HarnessClient
from ppharness.instance import find_free_port


def main(images=None):
    exe=Path(os.environ["APPDATA"])/"Brawl Online/netplay/Dolphin.exe"
    tools=Path(os.environ["BO_LLVM_BIN"])
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        link=d/"probe.ld"
        link.write_text("ENTRY(_start)\nSECTIONS { . = 0x80010000; .text : { *(.text*) } .rodata : { *(.rodata*) } }\n")
        subprocess.run([tools/"clang.exe","-target","powerpc-gekko-ibm-kuribo-eabi",
            "-std=c++17","-O3","-fno-exceptions","-fno-rtti","-ffreestanding","-fno-builtin",
            "-Iinclude",*(["-DFROM_MATCH"] if images else []),"-c","tests/sparse_timing.cpp","-o",d/"probe.o"],check=True)
        subprocess.run([tools/"ld.lld.exe","-T",link,d/"probe.o","-o",d/"probe.elf"],check=True)
        port=find_free_port()
        stop=d/"stop"
        args=["-b","-u",str(d/"probe user"),"-v","Null","-C","Dolphin.DSP.Muted=True",
              "-C","Dolphin.Core.EmulationSpeed=0","-C","Dolphin.Core.CPUThread=False",
              "-e",str(d/"probe.elf"),"--harness-port",str(port)]
        child=subprocess.Popen(["powershell.exe","-NoProfile","-File",
            Path(__file__).with_name("scene_hidden.ps1"),"-Exe",exe,
            "-Args",subprocess.list2cmdline(args),"-Seconds","65","-StopFile",stop])
        c=None
        try:
            c=HarnessClient.connect_with_retry(port,total_timeout=25,
                is_alive=lambda:child.poll() is None,timeout=10)
            c.wait_state("running",timeout=20)
            if images:
                size=len(images[0])
                if not 0<size<=0x200000 or size%1024 or len(images)!=9 or any(len(i)!=size for i in images):
                    raise ValueError("expected warmup, initial and seven equally sized frames")
                for seq,frame in enumerate(images,1):
                    deadline=time.monotonic()+7
                    while c.read_u32(0x80080000)!=10+seq:
                        if time.monotonic()>deadline:
                            raise RuntimeError(f"probe stalled at step {seq}")
                        time.sleep(.025)
                    for off in range(0,size,0x10000):
                        c.write_mem(0x80200000+off,frame[off:off+0x10000])
                    c.write_mem(0x80080038,struct.pack(">I",size//4))
                    c.write_mem(0x80080034,struct.pack(">I",seq))
            deadline=time.monotonic()+12
            while time.monotonic()<deadline:
                values=struct.unpack(">13I",c.read_mem(0x80080000,52))
                if values[0]==10:
                    break
                time.sleep(.15)
            print("Stage, warm, init, seven captures, restore, storage, bus",values)
            if values[0]!=10 or values[12]!=243000000:
                raise RuntimeError("incomplete probe or unexpected time base")
            print("Emulated milliseconds",[round(v/60750,3) for v in values[1:11]])
            if images:
                result=c.read_mem(0x80200000,size)
                if result!=images[1]:
                    raise RuntimeError("PowerPC restore failed byte verification")
                return result,dict(captureTicks=list(values[3:10]),restoreTicks=values[10],
                                   storageBytes=values[11],busHz=values[12])
        finally:
            if c:
                try:
                    c.quit()
                finally:
                    c.close()
            stop.touch()
            child.wait(timeout=20)


if __name__=="__main__":
    main()
