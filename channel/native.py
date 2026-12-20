from motion import *
def sky(n):
 # Rotating teal atmosphere using the same title screen colours as the launcher.
 rng=np.random.default_rng(222)
 y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]
 r=np.hypot(x,y);a=np.arctan2(y,x)
 noise=sum(amp*cv2.resize(rng.normal(size=(s,s)),(n,n),interpolation=cv2.INTER_CUBIC) for s,amp in [(7,.36),(18,.19),(40,.12),(100,.08),(256,.03)])
 basec=np.array([4,13,24])
 green=np.array([23,134,109])
 blue=np.array([21,82,139])
 f=(np.cos(a+1.65+.39*noise)+1)/2
 v=np.clip(.3+.45*np.exp(-((r-.52+.12*np.sin(a*2)+noise*.09)/.18)**2)+noise*.29,0,1)
 c=basec+(green*f[:,:,None]+blue*(1-f[:,:,None]))*v[:,:,None]
 c+=np.exp(-(r/.39)**2)[:,:,None]*[10,49,72]
 streaks=(np.maximum(0,np.cos(a*38+.65*np.sin(5*a)))**18+.8*np.maximum(0,np.sin(a*19))**6)
 c+=np.exp(-((r-.35)/.29)**2)[:,:,None]*streaks[:,:,None]*[9,16,18]
 for j in range(int(n*n*.005)):
  k,i=rng.integers(3,n-3,size=2)
  v=rng.uniform(.03,1)**3
  c[k,i]+=v*np.array([190,220,245])
  if v>.87:
   c[k-1:k+2,i-1:i+2]+=np.array([[0,.2,0],[.2,1,.2],[0,.2,0]])[:,:,None]*[92,115,122]
 return Image.fromarray(np.uint8(np.clip(c+np.array([0,1,1])*rng.uniform(-3,3,size=(n,n,1)),0,255)))
def title(icon=False):
 w,h=(148,36) if icon else (656,160)
 s=5;im=Image.new("RGBA",(w*s,h*s))
 d=ImageDraw.Draw(im)
 def render(word,role,sz,cy,edge=0):
  font=ImageFont.truetype(str(base/(role+'Font.ttf')),round(sz*s))
  l,t,r,b=d.textbbox((0,0),word,font=font)
  x=(w*s-r-l)//2;y=round(cy*s-(b+t)/2)
  assert x+l>0 and y+t>=0 and y+b<=h*s,(x,y,l,t,r,b)
  d.text((x,y+s),word,font=font,fill=(0,0,0,153),stroke_width=edge*s,stroke_fill=(0,0,0,153))
  d.text((x,y),word,font=font,fill=(255,255,255),stroke_width=edge*s,stroke_fill=(9,10,15,255))
 if icon:
  render("BRAWL ONLINE","title",13,17,1)
 else:
  render("BRAWL ONLINE","title",56,52,3)
  render("Project+ for Wii","menu",33,127,2)
 return im.resize((w,h),Image.Resampling.LANCZOS)
