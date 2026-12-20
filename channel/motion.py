"""Native Wii panes and matching video from local Brawl Online assets."""
import os,math,random,subprocess,sys,struct
from pathlib import Path
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from archive import *
base=Path(os.getenv("BO_FONTS",Path(os.getenv("APPDATA","."))/"Brawl Online/game-assets/theme/fonts"))
orbpath=Path(os.getenv("BO_ORB","bo-icon.png"))
def globe():
 n=196
 y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j];r=np.hypot(x,y)
 gl=np.zeros((n,n,4),np.uint8);gl[:,:,:3]=[105,227,255];gl[:,:,3]=np.uint8(210*np.exp(-((r-.59)/.17)**2))
 im=Image.fromarray(gl)
 raw=Image.open(orbpath).convert("RGBA").resize((n,n),Image.Resampling.LANCZOS)
 raw.putalpha(Image.fromarray(np.uint8(255*np.clip((.759-r)*12,0,1))))
 im.alpha_composite(raw)
 return im
