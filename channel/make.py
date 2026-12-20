from native import *
out=Path("native");out.mkdir(exist_ok=True)
def tracks(pic,items):
 def keys(p):
  return [(f,v,0.) for f,v in p]
 return pic,[(t,keys(p)) for t,p in items]
def export(icon):
 name='icon' if icon else 'banner'
 files=u8(Path(name+'.u8').read_bytes())
 ly='arc/blyt/'+name+'.brlyt';an='arc/anim/'+name+'.brlan'
 layout=files[ly]
 tex=[next(k.split('/')[-1] for k in files if k.endswith(suffix)) for suffix in ('Back.tpl','WadderMainSmall.tpl' if icon else 'WadderMain.tpl','Orb.tpl')]
 bg=sky(160 if icon else 512)
 face=title(icon);orb=globe()
 if icon:

  orb=orb.resize((80,80),Image.Resampling.LANCZOS)
 width=170 if icon else 832;height=96 if icon else 456
 speed=360/FRAMES
 bgsize=220 if icon else 980
 size=65 if icon else 176
 layers=[('Picture_00',bg,bgsize,bgsize,0),('Picture_02',orb,size,size,13 if icon else 112),('Picture_01',face,*((116,28) if icon else (560,136)),-31 if icon else -55)]
 for nm,img,x,y,dy in layers:
  layout=set_pic(layout,nm,(x,y),(0.,dy,0.))
  files['arc/timg/'+tex[int(nm[-1])]]=tpl(img,4 if nm=='Picture_00' else 5)
 files[ly]=layout
 pulse=[(0,1),(20,1.018),(46,1),(110,1.013),(157,1.04),(209,1),(355,1.022),(480,1),(605,1.022),(720,1)]
 shine=[(0,1),(14,1.065),(47,1),(146,1.07),(164,1.08),(220,1),(360,1.07),(480,1),(600,1.07),(720,1)]
 tracks0=[('Picture_00',[(5,[(0,0,speed),(720,360,speed)])]),tracks('Picture_02',[(6,shine),(7,shine)]),tracks('Picture_01',[(6,pulse),(7,pulse)])]
 files[an]=brlan(tracks0)
 packed=u8pack(files);assert u8(packed)==files
 (out/(name+'.u8')).write_bytes(packed)
 print(name,len(packed))
 def evaltrack(keys,t):
  for (a,v),(bb,v2) in zip(keys,keys[1:]):
   if t<=bb:
    k=(t-a)/(bb-a);return v+(v2-v)*(3-2*k)*k*k
  return keys[-1][1]
 def render(t):
  result=np.zeros((height,width,3),np.uint8)
  for nm,img,w,h,dy in layers:
   scale=1 if nm.endswith('0') else evaltrack(shine if nm.endswith('2') else pulse,t)
   M=cv2.getRotationMatrix2D((img.width/2,img.height/2),-t*speed if nm.endswith('0') else 0,w/img.width*scale)
   M[:,2]+=[(width-img.width)/2,(height-img.height)/2-dy]
   im=cv2.warpAffine(np.asarray(img),M,(width,height))
   if im.shape[-1]==3:result=im
   else:
    alpha=im[:,:,3,None].astype(np.float32)/255
    result=(result*(1-alpha)+im[:,:,:3]*alpha).astype(np.uint8)
  return result
 Image.fromarray(render(0)).save(out/(name+'.png'))
 if 'video' in sys.argv:
  cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-r','30','-i','-']
  if not icon and Path('menu.wav').exists():cmd+=['-i','menu.wav','-c:a','aac','-b:a','192k']
  cmd+=['-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(out/(name+'.mp4'))]
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  for t in range(0,720,2):p.stdin.write(render(t).tobytes())
  p.stdin.close();assert not p.wait()
if __name__=='__main__':
 export(False);export(True)
