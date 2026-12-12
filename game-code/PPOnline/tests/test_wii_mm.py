"""Run with embedded Python on Windows from PPOnline after setup_toolchain.py."""
import ctypes as c
import json
from pathlib import Path
import subprocess
import tempfile

bin_dir = next(Path("../../toolchains").glob("kuribo-llvm-*/bin")).resolve()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    p = Path(d)
    src = p/"wrapper.cpp"
    src.write_text(r"""
#include "wii/mm.h"
extern "C" __declspec(dllexport) unsigned run(char* out,unsigned cap,int k){
    const wii::Identity id={"test","dummy","RED#1","A\"B\n","0.1.0","dev","Project+:fixture"};
    const unsigned char blue[]={0x82,0x61,0x82,0x6b,0x82,0x74,0x82,0x64,0x81,0x94,0x82,0x50};
    return wii::encode(out,cap,id,(wii::Request)k,"192.0.2.1:41001",blue,k==2?12:0);
}
""")
    objs = []
    for f in [src,Path("source/wii/mm.cpp")]:
        obj = p/(f.stem+".obj")
        subprocess.run([bin_dir/"clang.exe","--target=x86_64-pc-windows-msvc","-O2","-Iinclude","-c",f,"-o",obj],check=True)
        objs.append(obj)
    dll=p/"mm.dll"
    subprocess.run([bin_dir/"lld.exe","-flavor","link","/dll","/noentry","/nodefaultlib","/out:"+str(dll),*objs],check=True)
    run=c.CDLL(str(dll)).run
    buf=c.create_string_buffer(1024)
    for k in range(3):
        n=run(buf,1024,k)
        assert n and n==len(buf.value)
        msg=json.loads(buf.value)
        assert msg["netcode"]==2 and msg["engine"]=="wii-native" and msg["platform"]=="wii"
        assert msg["type"]==("hello" if not k else "create-ticket")
        if k:
            assert msg["search"]==dict(mode=k,connectCode=list("ＢＬＵＥ＃１".encode("shift_jis")) if k==2 else [])
            assert msg["user"]["displayName"]=='A"B\n'
        else:
            assert msg["gameAlive"] and "search" not in msg
        assert run(buf,n+1,k)==n
        for size in range(1,n+1):
            buf[size]=b'!'
            assert not run(buf,size,k) and not buf.value and buf[size]==b'!'
    assert not run(buf,1024,3)
    print("PASS hello, Unranked, Direct, escaping, bounds, invalid mode")
