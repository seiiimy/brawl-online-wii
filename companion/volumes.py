"""Windows card discovery for Sarahkittyy's Brawl Online Wii companion."""
import ctypes
from dataclasses import dataclass
import os
from pathlib import Path
from shutil import disk_usage

@dataclass(frozen=True)
class Volume:
    root: Path
    filesystem: str
    serial: int
    removable: bool

    def check(self, target):
        if target==self.root and not self.removable and self.filesystem!="FAT32":
            raise ValueError("Choose a FAT32 card or a folder for staging, not the drive root.")
        if self.removable:
            if self.filesystem!="FAT32":
                raise ValueError(f"This drive uses {self.filesystem}. Choose a FAT32 card. Setup never formats drives.")
            if target!=self.root:
                raise ValueError(f"Select the card root {self.root} so the Homebrew Channel can find the launcher.")

    def label(self):
        free=disk_usage(self.root).free/1e9
        return f"{self.root}   {self.filesystem}   {free:.1f} GB free"

def volume(path):
    if os.name!="nt":
        return None
    target=Path(path).resolve(strict=True)
    kernel=ctypes.WinDLL("kernel32",use_last_error=True)
    drive=ctypes.create_unicode_buffer(32768)
    if not kernel.GetVolumePathNameW(str(target),drive,len(drive)):
        raise ctypes.WinError(ctypes.get_last_error())
    kind=kernel.GetDriveTypeW(drive.value)
    if kind not in (2,3):
        raise ValueError("Choose a local folder or removable card.")
    fs=ctypes.create_unicode_buffer(64)
    serial=ctypes.c_uint32()
    if not kernel.GetVolumeInformationW(drive.value,None,0,ctypes.byref(serial),None,None,fs,len(fs)):
        raise ctypes.WinError(ctypes.get_last_error())
    return Volume(Path(drive.value),fs.value.upper(),serial.value,kind==2)

def cards():
    if os.name!="nt":
        return []
    kernel=ctypes.WinDLL("kernel32",use_last_error=True)
    mask=kernel.GetLogicalDrives()
    items=[]
    for index in range(26):
        if not mask & (1<<index):
            continue
        drive=chr(65+index)+":\\"
        if kernel.GetDriveTypeW(drive)!=2:
            continue
        try:
            item=volume(drive)
            if item.removable:
                items.append((item,item.label()))
        except (OSError,ValueError):
            continue  # An empty reader is not a card.
    return items

def verify_volume(target, expected=None):
    target=Path(target).resolve(strict=True)
    current=volume(target)
    if expected is not None and current!=expected:
        raise ValueError("The selected drive changed. Choose it again before installing.")
    if current:
        current.check(target)
    return current
