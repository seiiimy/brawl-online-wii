"""GitHub-hosted release client. No long-lived publisher credentials."""
import hashlib, hmac, json, os, secrets, struct, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

BASE="https://brawl-wii-updates.firescribe-share-worker.workers.dev"
PIN=bytes.fromhex("04355ece57aa47246720708a3d5303e36c3e65d248e18aa982152195f22ec2eb3ecc0a264fb77c537ba58b6b63cf84299e09fed54dcfdf06fa3f36bff24e829d1d")
GAME="9ede3d188b42a9221396cc11db6eae9d54932e808fcf38c5d26cb1be24a021bf"
MAX_PAYLOAD=4*1024*1024
out=Path("console/build")
sha=lambda b:hashlib.sha256(b).hexdigest()

def get(url,data=None,headers=None):
    req=urllib.request.Request(url,data,{"User-Agent":"BrawlWii/5",**(headers or {})})
    try:
        with urllib.request.urlopen(req,timeout=40) as res:
            result=res.read(MAX_PAYLOAD+53)
            if len(result)>MAX_PAYLOAD+52:
                raise ValueError("Oversized update response")
            return result
    except urllib.error.HTTPError as exc:
        if url.startswith(BASE):
            detail=exc.read(100)
            if detail.startswith(b"Release identity check "):
                print(detail.decode())
        raise

def authenticated(path,v,data=b""):
    audience=f"brawl-wii/release/{path}/{v}/{sha(data)}"
    url=os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]+"&audience="+urllib.parse.quote(audience,safe="")
    jwt=json.loads(get(url,headers={"Authorization":"Bearer "+os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]}))["value"]
    import base64,time
    claims=json.loads(base64.urlsafe_b64decode(jwt.split(".")[1]+"==="))
    fields="repository repository_id repository_owner_id actor_id ref event_name ref_type workflow_ref runner_environment".split()
    print("Build identity",{k:claims.get(k) for k in fields},"same workflow",claims.get("workflow_sha")==claims.get("sha"),
          "audience match",claims.get("aud")==audience,"expires in",int(claims["exp"])-int(time.time()))
    return get(BASE+"/release/"+path,data,{"Authorization":"Bearer "+jwt,"X-Build":str(v),"Content-Type":"application/octet-stream"})

def status(game=False):
    info=json.loads(get(BASE+("/release/game-status" if game else "/release/status")))
    if bytes.fromhex(info["publicKey"])!=PIN:
        raise SystemExit("Unexpected release key")
    return int(info["version"])

def current(key,kind,v):
    msg=struct.pack(">4sI8s16x",kind,v,secrets.token_bytes(8))
    data=get(BASE+"/v1",msg+hmac.digest(key,msg,"sha256"),{"Content-Type":"application/octet-stream"})
    if (len(data)<52 or data[:4]!=b"BWR1" or data[8:16]!=msg[8:16] or
        int.from_bytes(data[16:20],"big")!=len(data)-52 or
        not hmac.compare_digest(data[-32:],hmac.digest(key,data[:-32],"sha256"))):
        raise SystemExit("Invalid live reply")
    return (b"BWC1" if kind in (b"BWU1",b"BWU2") else b"BWG1")+data[4:8]+data[20:-32]

def verify(package,version,dol,product=b"BWC1"):
    if len(package)!=len(dol)+72 or package[:8]!=struct.pack(">4sI",product,version) or package[72:]!=dol:
        raise SystemExit("Wrong signed build")
    def integer(b):
        b=b.lstrip(bytes(1)) or bytes(1)
        if b[0]&128: b=bytes(1)+b
        return bytes((2,len(b)))+b
    der=integer(package[8:40])+integer(package[40:72])
    (out/"pub.der").write_bytes(bytes.fromhex("3059301306072a8648ce3d020106082a8648ce3d030107034200")+PIN)
    (out/"sig.der").write_bytes(bytes((48,len(der)))+der)
    subprocess.run(["openssl","dgst","-sha256","-keyform","DER","-verify",out/"pub.der","-signature",out/"sig.der"],
                   input=package[:8]+dol,check=True)

def player_asset():
    path=Path("gameplay/PPOnline.rel")
    if path.is_symlink(): raise SystemExit("Expected a regular gameplay file")
    if not path.exists(): return None
    data=path.read_bytes()
    if (not 65536<=len(data)<=MAX_PAYLOAD-64 or data[:4]!=bytes.fromhex("00005051") or
            b"plugins/bo-player.bin" not in data or b"bo-test.bin" in data or
            b"mm.brawlonline.net" not in data):
        raise SystemExit("Expected an interactive player build without staging profiles")
    return data

def main():
    out.mkdir(exist_ok=True)
    if sys.argv[1]=="configure":
        v=status()+1
        key=authenticated("config",v)
        if len(key)!=32: raise SystemExit("Provisioning failed")
        (out/"channel.h").write_text("static const unsigned char channel[]={"+",".join(map(str,key))+"};\n")
        (out/"number").write_text(str(v))
        print(f"Building Brawl Online for Wii v{v}")
        return
    v=int((out/"number").read_text())
    dol=(out/"boot.dol").read_bytes()
    key=authenticated("config",v)
    if len(key)!=32 or key not in dol or PIN not in dol or not 65536<=len(dol)<=MAX_PAYLOAD-64:
        raise SystemExit("Invalid client or missing update configuration")
    if v==41 and len(dol)+64>1024*1024:
        raise SystemExit("The v40 migration build must fit the installed receiver")
    if any(tag not in dol for tag in (b"BWU2",b"BWG3")):
        raise SystemExit("Expected the large-update launcher")
    legacy=current(key,b"BWG1",0)
    if sha(legacy)!=GAME: raise SystemExit("Legacy game changed")
    game=current(key,b"BWG3",0)
    g=status(True)
    if g==3:
        if game!=legacy: raise SystemExit("Initial game mismatch")
    else:
        verify(game,g,game[72:],b"BWG1")
    player=player_asset()
    latest=subprocess.check_output(["gh","api","repos/seiiimy/brawl-online-wii/git/ref/heads/crossplay/input-session","--jq",".object.sha"],text=True).strip()
    if latest!=os.environ["GITHUB_SHA"] or status()!=v-1:
        raise SystemExit("Superseded build. Recheck newest push.")
    if player is not None and player!=game[72:]:
        g+=1
        game=authenticated("game",g,player)
        verify(game,g,player,b"BWG1")
        if current(key,b"BWG3",g-1)!=game:
            raise SystemExit("Gameplay delivery mismatch")
    pack=authenticated("checker",v,dol)
    verify(pack,v,dol)
    if current(key,b"BWU2",v-1)!=pack or current(key,b"BWG1",0)!=legacy or current(key,b"BWG3",0)!=game:
        raise SystemExit("Wii delivery mismatch")
    if len(pack)<=1024*1024+8 and current(key,b"BWU1",v-1)!=pack:
        raise SystemExit("Legacy Wii delivery mismatch")
    (out/"checker.bwc").write_bytes(pack)
    (out/"game.bwg").write_bytes(game)
    print(f"Confirmed live Brawl Online for Wii v{v}, Game {g}. SHA256 {sha(pack)}, {sha(game)}")
    description="Menu test only." if g==3 else "Gameplay preview."
    subprocess.run(["gh","release","create",f"wii-321-g{g}-c{v}","--target",latest,"--prerelease",
        "--title",f"Brawl Online for Wii v{v} / Game {g}","--notes",f"Open Brawl Online for Wii online. Reopen if prompted, then press A on Start. Minus or GameCube L checks again. Game {g}. {description} Source {latest}. Checker SHA256 {sha(pack)}. Game SHA256 {sha(game)}",out/"checker.bwc",out/"game.bwg"],check=True)

if __name__=="__main__":main()
