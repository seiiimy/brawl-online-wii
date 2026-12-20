"""Explicit personal Wii account link. No password or launcher session on the card."""
import hashlib
import os
import re
import secrets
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
CHAT_NAME = "bo-chat.bin"

def chat_key():
    """This install's chat identity (game-code chat_store.h): "BWC1", the Ed25519 seed, 32 more random bytes, CRC-32."""
    body=b"BWC1"+secrets.token_bytes(64)
    return body+struct.pack(">I",zlib.crc32(body))

def chat_valid(data):
    return (len(data)==72 and data[:4]==b"BWC1" and any(data[4:36]) and
            zlib.crc32(data[:68])==int.from_bytes(data[68:],"big"))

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

SD_CODE = "bd3ecff31f6e44e94d191dd8d6e4ea8c15736234f038872b60bdf7c81dbfe525"
SD_LOADER = "2e03afac0c83289660f6d3c25ba32b1fc0c1c83aadaf378e3b88a182d74e9edd"
USB_LOADER = "3f14eb507e0b236547a4d261ce633c7d61ac358bec486c5b4c203d3716fa3cc4"
USB_CODES = {
    "5f2ddcb774445a79995492d1f441adcd22c47d74a578143ce18e5bfbcd6bfb03",
    "d2f2223e631f0cb81ef5e2c0a25d2f835204ef1d9975681e9e3eac9dadb0a0d5",
    "68803b76f9175a74f2e7ed561e509c05e3e410934b32a25c593eceec0ee130f1",
    "f61e336adf6f3fbfc09870bcaac520a744eb05bda52bcf1ad120bcc3773c42d1",
    "d0debe3aa66c867965e85f2566f21cf5367d21d4f9c9226b8b355f52a8f3e3ae",
    "61e8f0bd74a569bfd517a3b0fa5c166902567de5042f9089e687bf0b35c97423",
    "6a236720995dc8c14c03dfa7755b0e79cd82ae28a1c63b840033cfef26e47add",
    "3e66dcbd8668f01839073d32890c21bb81f29b9084077bb18629cad4f9a52034",
    "d48782e2aa8fad3f98c74538e0e4c5092a438eca4d58882ae2e450502b07607d",
    "f2d5250a4c2a25150b234e40b60ebb8f85e144a394bba9e8a70d3dc05bb2db00",
}


def build_key(root):
    # The integrated app boots its loader directly. USB setup deliberately
    # omits apps/project+, and an old copy there must not override the loader.
    apps=root/"apps"
    snapshots.check_path(apps)
    folder=apps/"brawl-wii-check"
    if folder.exists():
        snapshots.check_path(folder)
    loader=folder/"loader.dol"
    if loader.exists():
        snapshots.check_path(loader)
        boot=snapshots.digest(loader)
        if boot not in (SD_LOADER, USB_LOADER):
            raise AccountError("Check the Brawl Online for Wii loader on this drive.")
    else:
        app=apps/"project+"
        for path in (app,app/"boot.dol"):
            snapshots.check_path(path)
        boot=snapshots.digest(app/"boot.dol")
        if boot not in ("ccf42b99dc2d25b7b18886c3843441c4a8fed227244cc0e2860ccdd0874d4e08",
                         "68d761c2549119419156766d90382a1fe227c3daacb5f6c43c45ebef9d363130"):
            raise AccountError("Choose the Project+ 3.2.1 Wii drive.")
    allowed=USB_CODES if boot==USB_LOADER else {SD_CODE}
    text="boot="+boot+"\n"
    for name in ("NETPLAY.GCT","NETBOOST.GCT","RSBE01.GCT","BOOST.GCT"):
        path=root/"Project+"/name
        digest="-"
        if path.exists():
            snapshots.check_path(path)
            digest=snapshots.digest(path)
        if (name=="NETPLAY.GCT" and digest!="-") or (name=="RSBE01.GCT" and digest not in allowed):
            raise AccountError("Use the matching Project+ 3.2.1 Wii codes and loader. Existing files were kept.")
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
        ensure_chat(root,volume)
    except (ValueError,OSError):
        raise AccountError("Cannot verify the card. Check its connection and available space.") from None

def ensure_chat(root,volume):
    """Makes bo-chat.bin beside the profile if there is no good one. True: there is one now. A good one is never
    touched: it is who this install is to the players who ignored or reported it. Chat works without the file (the
    game then makes an identity for the session), so a failure here is no failed link."""
    try:
        path=destination(root,volume).with_name(CHAT_NAME)
        if path.exists():
            snapshots.check_path(path)
            if chat_valid(path.read_bytes()[:73]):
                return True
        data=chat_key()
        with tempfile.NamedTemporaryFile(dir=path.parent,prefix=".bo-chat-",delete=False) as stream:
            temp=Path(stream.name)
            try:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
                stream.close()
                if destination(root,volume).parent!=path.parent or temp.read_bytes()!=data:
                    return False
                os.replace(temp,path)
            finally:
                stream.close()
                if temp.exists():
                    temp.unlink()
        return path.read_bytes()==data
    except (ValueError,OSError):
        return False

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
