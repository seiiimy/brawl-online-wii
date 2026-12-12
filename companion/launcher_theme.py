"""Use the player's own cached Brawl Online menu theme. No game files in the EXE."""
from pathlib import Path
import ctypes, os
from tkinter import ttk

def font_data():
    base=Path(os.getenv("APPDATA",""))/"Brawl Online/game-assets/theme"
    from PIL import ImageFont
    fonts=[]
    for name,size in (("menu",15),("title",18)):
        path=base/"fonts"/(name+"Font.ttf")
        if not path.is_file() or path.stat().st_size>2000000: raise ValueError()
        face=ImageFont.truetype(str(path),size)
        fonts.append((face,path))
    return base,fonts

def atlas():
    # 190 bounded printable ASCII bitmaps. No font parser in the Wii executable.
    from PIL import Image,ImageDraw
    data=bytearray()
    for face,_ in font_data()[1]:
        for code in range(32,127):
            char=chr(code)
            image=Image.new("L",(25,30))
            w=max(1,min(25,round(face.getlength(char))))
            ImageDraw.Draw(image).text((0,0),char,font=face,fill=255)
            data.append(w)
            data.extend(image.tobytes())
    return bytes(data)

def setup(root):
    from PIL import Image, ImageTk
    base,fonts=font_data()
    for _,path in fonts:
        if not ctypes.windll.gdi32.AddFontResourceExW(str(path),16,0): raise ValueError()
    def asset(name,size):
        file=base/"textures"/(name+".png")
        if file.stat().st_size>1000000: raise ValueError()
        with Image.open(file) as img:
            if img.size!=size: raise ValueError()
            return img.convert("RGBA")
    gradient=asset("background",(4,1024))
    top,mid,bottom=[gradient.getpixel((0,y))[:3] for y in (0,512,1023)]
    rgb=lambda v:"#%02x%02x%02x"%tuple(v)
    light=lambda c,f:tuple(min(255,round(k*f)) for k in c)
    bg,shell=rgb(mid),rgb(light(mid,0.7))
    images=[]
    def plate(name,size,tint):
        mask=asset(name,size)
        r,_,_,a=mask.split()
        im=Image.merge("RGBA",tuple(r.point(lambda v:v*k/255) for k in tint)+(a,))
        if name=="button": im=im.resize((24,24),Image.Resampling.LANCZOS)
        result=ImageTk.PhotoImage(im,master=root)
        images.append(result)
        return result
    normal=plate("button",(48,48),top)
    hover=plate("button",(48,48),light(top,1.2))
    selected=plate("buttonSelected",(40,32),light(top,1.2))
    panel=plate("panel",(32,24),bottom)
    style=ttk.Style(root)
    for name,mask,border in [("Brawl",normal,8),("BrawlMenu",selected,7),("BrawlPanel",panel,7)]:
        style.element_create(name+".frame","image",mask,("active",hover if name=="Brawl" else mask),border=border,sticky="nsew")
        style.layout(name+".TButton",[(name+".frame",{"sticky":"nsew","children":[("Button.padding",{"sticky":"nsew","children":[("Button.label",{"sticky":"nsew"})]})]})])
        style.configure(name+".TButton",background=bg,foreground="#f7f7f7",font=("BrawlMenu",-16),padding=(9,4),anchor="center")
        style.map(name+".TButton",foreground=[("disabled","#a4b6b6"),("active","white")])
    root._launcher_images=images
    return bg,shell,"BrawlMenu","BrawlTitle"
