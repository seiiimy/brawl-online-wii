"""Explicit personal Wii account link. No password or launcher session on the card."""
import hashlib
import os
import re
import struct
import tempfile
from pathlib import Path
import zlib
from accounts import AccountError
import snapshots
import updates
from volumes import verify_volume

PROFILE = struct.Struct(">4s64s256s9s61s42s")
NAME = "bo-player.bin"

def encode(user, game):
    def field(key, size):
        value=user.get(key)
        if not isinstance(value,str) or not value.strip() or not value.isprintable():
            raise AccountError("Refresh your Brawl Online profile and try again.")
        raw=value.encode("utf8")
        if len(raw)>=size or (key!="displayName" and not value.isascii()):
            raise AccountError("This profile does not fit the Wii account format.")
        return raw
    code=field("connectCode",9)
    if not re.fullmatch(rb"[A-Z]{2,4}#[1-9][0-9]{0,3}",code):
        raise AccountError("Check your connect code in Brawl Online.")
    if not re.fullmatch(r"Project\+:[0-9a-f]{32}",game):
        raise AccountError("Check the Project+ installation.")
    body=PROFILE.pack(b"BWA1",field("uid",64),field("playKey",256),code,
                      field("displayName",61),game.encode("ascii"))
    return body+struct.pack(">I",zlib.crc32(body))

def destination(root,volume):
    root=Path(root)
    verify_volume(root,volume)
    snapshots.check_card(root)
    folder=root
    for item in ("Project+","pf","plugins"):
        folder=folder/item
        snapshots.check_path(folder)
        if not folder.is_dir():
            raise ValueError("Choose the card with Project+ installed.")
    path=folder/NAME
    if path.exists():
        snapshots.check_path(path)
    return path

def build_key(root):
    app=root/"apps"/"project+"
    for path in (root/"apps",app,app/"boot.dol"):
        snapshots.check_path(path)
    boot=snapshots.digest(app/"boot.dol")
    if boot not in ("ccf42b99dc2d25b7b18886c3843441c4a8fed227244cc0e2860ccdd0874d4e08",
                     "68d761c2549119419156766d90382a1fe227c3daacb5f6c43c45ebef9d363130"):
        raise AccountError("Choose the Project+ 3.2.1 Wii card.")
    text="boot="+boot+"\n"
    for name in ("NETPLAY.GCT","NETBOOST.GCT","RSBE01.GCT","BOOST.GCT"):
        path=root/"Project+"/name
        digest=snapshots.digest(path) if path.exists() else "-"
        if (name=="NETPLAY.GCT" and digest!="-") or (name=="RSBE01.GCT" and
                digest!="bd3ecff31f6e44e94d191dd8d6e4ea8c15736234f038872b60bdf7c81dbfe525"):
            raise AccountError("Use the Wii edition of Project+ 3.2.1. Existing files were kept.")
        text+=name+"="+digest+"\n"
    return "Project+:"+hashlib.sha256(text.encode()).hexdigest()[:32]

def require_player_build(root,plugin):
    folder=root/"apps"/"brawl-wii-check"
    receipt=folder/"game.bwg"
    try:
        for item in (folder,receipt,plugin):
            snapshots.check_path(item)
        with receipt.open("rb") as stream:
            data=stream.read(updates.MAX+45)
        if (data[:4]!=b"BWR1" or len(data)>updates.MAX+44 or
                int.from_bytes(data[16:20],"big")!=len(data)-52):
            raise ValueError
        package=b"BWG1"+data[4:8]+data[20:-32]
        version=updates.verify(package,b"BWG1")
        if snapshots.digest(plugin)!=hashlib.sha256(package[72:]).hexdigest():
            raise ValueError
    except (ValueError,OSError):
        raise AccountError("Open Wii Check online to verify the signed game update. No login saved.") from None
    if version<=3 or b"plugins/bo-player.bin" not in package[72:]:
        raise AccountError("This Wii preview has no player login. Wait for the gameplay update. No login saved.")

def link(account,root,volume,backup=True):
    if account._staging:
        raise AccountError("A test login cannot be linked to a player's card.")
    try:
        path=destination(root,volume)
        if path.exists():
            raise AccountError("A link already exists. Unlink it before switching accounts.")
        if (path.parent/"bo-test.bin").exists() or not (path.parent/"PPOnline.rel").is_file():
            raise AccountError("Install the signed Wii game plugin first.")
        require_player_build(root,path.parent/"PPOnline.rel")
        game=build_key(root)
        if backup:
            snapshots.snapshot(root,volume,lambda *_:None)
        data=encode(account.game_identity(),game)
        if destination(root,volume)!=path or build_key(root)!=game:
            raise ValueError
        require_player_build(root,path.parent/"PPOnline.rel")
        # Windows rename fails if another link appeared during the write.
        # Keep incomplete writes out of the path read by the game.
        if os.name=="nt":
            with tempfile.NamedTemporaryFile(dir=path.parent,prefix=".bo-player-",delete=False) as stream:
                temp=Path(stream.name)
                try:
                    stream.write(data)
                    stream.flush()
                    os.fsync(stream.fileno())
                    stream.close()
                    if destination(root,volume)!=path or temp.read_bytes()!=data:
                        raise ValueError
                    temp.rename(path)
                finally:
                    stream.close()
                    if temp.exists() and destination(root,volume)==path:
                        temp.unlink()
        else:
            with path.open("xb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
        if destination(root,volume).read_bytes()!=data:
            raise OSError
    except (ValueError,OSError):
        raise AccountError("Cannot verify the card. Check its connection and available space.") from None

def unlink(root,volume):
    try:
        path=destination(root,volume)
        with path.open("rb") as stream:
            data=stream.read(PROFILE.size+5)
        if len(data)!=PROFILE.size+4 or data[:4]!=b"BWA1" or zlib.crc32(data[:-4])!=int.from_bytes(data[-4:],"big"):
            raise AccountError("No recognizable Wii account link. Files kept.")
        if destination(root,volume)!=path or path.read_bytes()!=data:
            raise ValueError
        path.unlink()
    except (ValueError,OSError):
        raise AccountError("Check that the linked Wii card is connected.") from None
