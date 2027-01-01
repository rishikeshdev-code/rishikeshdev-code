from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
import numpy as np, os, math, random
os.makedirs("dist", exist_ok=True)
RED=(255,21,56); BG=(5,5,6)
def first_frame(path, size=None):
    im=Image.open(path); im.seek(0); im=im.convert("RGB")
    if size: im.thumbnail(size, Image.Resampling.LANCZOS)
    return im
# Build a wide hero from the repository's existing portrait asset; no substitute face is used.
portrait=first_frame("assets/profile-portrait.jpg", (520,520))
W,H=1600,540
canvas=Image.new("RGB",(W,H),BG)
# dark grid
d=ImageDraw.Draw(canvas)
for x in range(0,W,28): d.line((x,0,x,H),fill=(22,10,14),width=1)
for y in range(0,H,28): d.line((0,y,W,y),fill=(22,10,14),width=1)
# left portrait crop, preserve source pixels
pw,ph=portrait.size
crop=portrait.crop((max(0,(pw-min(pw,ph))//2),max(0,(ph-min(pw,ph))//2),max(pw,ph),max(pw,ph))) if pw!=ph else portrait
crop=crop.resize((500,500),Image.Resampling.LANCZOS)
canvas.paste(crop,(30,20))
# subtle red frame and right typography
d=ImageDraw.Draw(canvas)
d.rectangle((20,12,540,528),outline=RED,width=3)
font_path="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
small=ImageFont.truetype(font_path,24); big=ImageFont.truetype(font_path,70); body=ImageFont.truetype(font_path,22)
d.text((600,110),"// FRONTEND DEVELOPER",font=small,fill=RED)
d.text((590,190),"RISHIKESH",font=big,fill=RED)
d.text((590,275),"DUBEY_",font=big,fill=RED)
d.text((600,355),"BUILDING DIGITAL EXPERIENCES",font=body,fill=(238,233,236))
d.text((600,390),"WITH CODE AND CREATIVITY.",font=body,fill=(238,233,236))
for i,label in enumerate(["FRONTEND DEVELOPER","CREATIVE BUILDER","PROBLEM SOLVER"]):
    x=600+i*300
    d.rounded_rectangle((x,445,x+270,495),radius=8,outline=RED,width=2)
    d.text((x+15,460),label,font=ImageFont.truetype(font_path,13),fill=(238,233,236))
canvas.save("dist/hero-banner.png", optimize=True)
# Particle assembly/disassembly from the actual existing animated portrait.
im=first_frame("assets/profile-portrait.jpg",(360,360)).resize((360,360),Image.Resampling.LANCZOS)
arr=np.array(im); mask=arr.max(axis=2)>28
yy,xx=np.where(mask); rng=np.random.default_rng(2027)
N=min(16000,len(xx)); ids=rng.choice(len(xx),N,replace=False)
target=np.stack([xx[ids],yy[ids]],axis=1).astype(float); colors=arr[yy[ids],xx[ids]]
start=np.stack([rng.uniform(-60,420,N),rng.uniform(-60,420,N)],axis=1)
frames=[]
seq=[("in",i/29) for i in range(30)]+[("hold",1) for _ in range(10)]+[("out",i/29) for i in range(30)]
for mode,t in seq:
    if mode=="in": e=t*t*(3-2*t); pos=start*(1-e)+target*e; alpha=255
    elif mode=="hold": pos=target; alpha=255
    else: e=t*t*(3-2*t); pos=target*(1-e)+start*e; alpha=255
    frame=Image.new("RGBA",(360,360),(0,0,0,255))
    glow=Image.new("RGBA",(360,360),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse((70,35,290,330),fill=(255,21,56,int(alpha*.10)))
    frame=Image.alpha_composite(frame,glow.filter(ImageFilter.GaussianBlur(24)))
    fd=ImageDraw.Draw(frame)
    for (px,py),c in zip(pos,colors):
        if -2<=px<362 and -2<=py<362:
            fd.rectangle((int(px),int(py),int(px)+2,int(py)+2),fill=(int(c[0]),int(c[1]),int(c[2]),alpha))
    frames.append(frame.convert("RGB").quantize(colors=112,method=Image.Quantize.FASTOCTREE))
frames[0].save("dist/portrait-particles.gif",save_all=True,append_images=frames[1:],duration=65,loop=0,optimize=True,disposal=2)
# Independent name reveal
font=ImageFont.truetype(font_path,54); name="RISHIKESH DUBEY"; nframes=[]
for i in range(34):
    im=Image.new("RGB",(1000,150),BG); dr=ImageDraw.Draw(im)
    dr.line((25,25,975,25),fill=(90,15,30)); dr.line((25,125,975,125),fill=(90,15,30))
    s=name[:round(len(name)*min(1,i/24))]
    dr.text((40,48),s,font=font,fill=RED)
    if i%2==0:
        xx=40+int(dr.textlength(s,font=font)); dr.rectangle((xx,53,xx+16,110),fill=RED)
    nframes.append(im.quantize(colors=96,method=Image.Quantize.FASTOCTREE))
for i in range(8):
    im=Image.new("RGB",(1000,150),BG); dr=ImageDraw.Draw(im); dr.text((40,48),name,font=font,fill=RED)
    if i%2==0:
        xx=40+int(dr.textlength(name,font=font)); dr.rectangle((xx,53,xx+16,110),fill=RED)
    nframes.append(im.quantize(colors=96,method=Image.Quantize.FASTOCTREE))
nframes[0].save("dist/name-animation.gif",save_all=True,append_images=nframes[1:],duration=75,loop=0,optimize=True,disposal=2)
# Arcade snake loop
W,H=900,240; path=[]
for x in range(80,821,20): path.append((x,80))
for y in range(100,181,20): path.append((820,y))
for x in range(800,79,-20): path.append((x,180))
for y in range(160,99,-20): path.append((80,y))
sframes=[]
for step in range(len(path)+1):
    im=Image.new("RGB",(W,H),BG); dr=ImageDraw.Draw(im)
    for x in range(20,W,20): dr.line((x,55,x,H-20),fill=(27,12,17))
    for y in range(60,H-20,20): dr.line((20,y,W-20,y),fill=(27,12,17))
    dr.text((28,20),"SNAKE // ARCADE MODE",font=ImageFont.truetype(font_path,18),fill=RED)
    for k in range(14):
        px,py=path[(step-k)%len(path)]; r=9 if k==0 else max(5,8-k//4)
        col=(255,65,90) if k==0 else RED if k<5 else (130,13,38)
        dr.rounded_rectangle((px-r,py-r,px+r,py+r),radius=4,fill=col)
    fx,fy=path[(step+80)%len(path)]; dr.ellipse((fx-6,fy-6,fx+6,fy+6),fill=(255,90,110))
    sframes.append(im.quantize(colors=64,method=Image.Quantize.FASTOCTREE))
sframes[0].save("dist/snake-game.gif",save_all=True,append_images=sframes[1:],duration=75,loop=0,optimize=True,disposal=2)
print("Generated:", [(f,os.path.getsize("dist/"+f)) for f in os.listdir("dist") if f.endswith((".png",".gif"))])
