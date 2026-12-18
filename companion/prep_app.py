"""Signed game-preparation companion. Mac uses system OpenSSL, Windows CNG."""
import hashlib
import hmac
import os
from pathlib import Path
import secrets
import struct
import subprocess
import sys
import tempfile
import types
import urllib.request

BUILD=16
HERE=Path(__file__).resolve().parent
URL="https://brawl-wii-updates.firescribe-share-worker.workers.dev/prep"
PIN=bytes.fromhex("dee4d2abf0f5630111a2abfe76985765acc258d3c8113c362f2b0da0b377124c721819982eb084a283923cffe267a0966350d2c155fe4eb0836dd0bb8f0531ba")


def signature(data,openssl="/usr/bin/openssl"):
    if not 1000<len(data)<=524288 or data[:4]!=b"BWP2":
        raise ValueError("Wrong package")
    if sys.platform=="win32" and openssl=="/usr/bin/openssl":
        import updates
        return updates.verify_signature(data)
    def integer(n):
        n=n.lstrip(bytes(1)) or bytes(1)
        if n[0]&128:
            n=bytes(1)+n
        return bytes([2,len(n)])+n
    sig=integer(data[8:40])+integer(data[40:72])
    with tempfile.TemporaryDirectory() as tmp:
        key=Path(tmp)/"public.der"
        key.write_bytes(bytes.fromhex("3059301306072a8648ce3d020106082a8648ce3d03010703420004")+PIN)
        proof=Path(tmp)/"signature.der"
        proof.write_bytes(bytes([48,len(sig)])+sig)
        result=subprocess.run([openssl,"dgst","-sha256","-keyform","DER","-verify",str(key),"-signature",str(proof)],
                              input=data[:8]+data[72:],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
        if result.returncode:
            raise ValueError("Bad signature")
    return int.from_bytes(data[4:8],"big")


def fetch(version):
    key=(HERE/"prep-client.bin").read_bytes()
    if len(key)!=32:
        raise ValueError("Invalid client")
    msg=b"BWP2"+struct.pack(">I",version)+secrets.token_bytes(24)
    req=urllib.request.Request(URL,msg+hmac.digest(key,msg,"sha256"),{"User-Agent":"BrawlWii/5","Content-Type":"application/octet-stream"})
    with urllib.request.urlopen(req,timeout=7) as response:
        return response.read(524289)


def load_app():
    import brawl_sd
    best=BUILD
    module=brawl_sd
    cache=Path.home()/".brawl-wii"/"game-prep.bwp"
    for network in (False,True):
        try:
            if not network and (not cache.exists() or cache.stat().st_size>524288):
                continue
            data=fetch(best) if network else cache.read_bytes()
            if not data:
                continue
            version=signature(data)
            if version<=best:
                continue
            code=compile(data[72:],"<signed Brawl game preparation>","exec")
            candidate=types.ModuleType("signed_game_prep")
            exec(code,candidate.__dict__)
            if not callable(getattr(candidate,"prepare_small",None)):
                continue
            if network:
                cache.parent.mkdir(parents=True,exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=cache.parent,delete=False) as tmp:
                    tmp.write(data)
                os.replace(tmp.name,cache)
            module,best=candidate,version
        except (OSError,ValueError,ImportError,subprocess.SubprocessError,SyntaxError):
            if network:
                print("Update unavailable. Using the installed companion.")
    print("Brawl game preparation",best,flush=True)
    return module


def run(source,destination):
    app=load_app()
    root=app.prepare_small(source,destination)
    parts=app.check_set(root/"wbfs/RSBE01/RSBE01.wbfs")
    return root/"wbfs",sum(p.stat().st_size for p in parts)


if __name__=="__main__":
    try:
        folder,total=run(sys.argv[1],sys.argv[2])
        print("Verified game copy, %.2f GB. Keep every part together." % (total/1e9))
        print("Back up the card before copying. Never replace or merge a game folder.")
        subprocess.run(["/usr/bin/open",str(folder)],check=True)
    except (OSError,ValueError,subprocess.SubprocessError) as error:
        sys.exit(str(error))
