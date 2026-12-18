"""Reel Kit × Cinetic Studio. Deterministic 60 fps portrait promo.
Run with Python + Pillow + NumPy + OpenCV. FFmpeg must be on PATH.
"""
import argparse, functools, json, math, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE=Path(__file__).resolve().parent; ROOT=HERE.parent.parent
sys.path.insert(0,str(HERE/'vendor/cinetic-studio/scripts'))
import fx
W,H,FPS=1080,1920,60
DURATION=21.6
INK='#101416'; WHITE='#f5f5e9'; LIME='#d0fb55'; MUTED='#9aa4a3'

@functools.lru_cache(None)
def font(size,weight=450):
    f=ImageFont.truetype(str(HERE/'fonts/Inter.ttf'),size)
    f.set_variation_by_axes([32,weight]); return f

def text(im,s,y,size=70,fill=WHITE,x=540,weight=450):
    d=ImageDraw.Draw(im); f=font(size,weight); box=d.textbbox((0,0),s,font=f)
    d.text((x-(box[2]+box[0])/2,y-(box[3]+box[1])/2),s,font=f,fill=fill)

def ease(v): return 1-(1-min(1,max(0,v)))**4
def mix(a,b,p):return a+(b-a)*p

@functools.lru_cache(None)
def asset(kind,n=75):
    return Image.open(HERE/'assets'/kind/f'{min(89,max(0,n)):03}.png').convert('RGB')

@functools.lru_cache(None)
def demo(kind,n):
    f=Image.open(ROOT/'docs'/('flow_sorani.gif' if kind=='flow' else 'night_english.gif'))
    f.seek(n%f.n_frames);return f.convert('RGB')

def card(im,pic,x,y,w,h=None,r=24,stroke=None):
    w=max(2,int(w));h=int(h or w*16/9);x=int(x);y=int(y)
    pic=pic.resize((w,h),Image.Resampling.LANCZOS)
    mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    shadow=Image.new('RGBA',(w+70,h+70));ImageDraw.Draw(shadow).rounded_rectangle((35,35,w+35,h+35),r,fill=(0,0,0,140))
    im.paste(shadow.filter(ImageFilter.GaussianBlur(18)),(x-35,y-17),shadow.filter(ImageFilter.GaussianBlur(18)))
    im.paste(pic,(x,y),mask)
    if stroke: ImageDraw.Draw(im).rounded_rectangle((x,y,x+w,y+h),r,outline=stroke,width=3)

def base(light=False):
    im=Image.new('RGB',(W,H),'#eceee4' if light else INK);d=ImageDraw.Draw(im)
    grid='#e1e4da' if light else '#1a2021'
    for x in range(0,W,90): d.line((x,0,x,H),fill=grid)
    for y in range(0,H,90): d.line((0,y,W,y),fill=grid)
    return im

def brand(im,light=False):
    d=ImageDraw.Draw(im); c=INK if light else LIME
    d.rounded_rectangle((110,186,166,242),radius=13,fill=c)
    d.polygon([(131,200),(131,228),(151,214)],fill=LIME if light else INK)
    d.text((184,191),'Reel Kit',font=font(40,550),fill=INK if light else WHITE)

def footer(im,label,num,light=False):
    fill='#596260' if light else MUTED
    text(im,label,1690,28,fill)
    d=ImageDraw.Draw(im)
    for i in range(5):d.rounded_rectangle((436+i*44,1754,462+i*44,1758),2,fill=(INK if light else LIME) if i==num else ('#c5cbc1' if light else '#35403d'))

def scene(k,t):
    light=k==3;im=base(light);brand(im,light)
    if k==0:
        text(im,'Your footage.',385,88)
        text(im,'Made into a reel.',490,48,MUTED)
        p=ease((t-.18)/1.15)
        # Three actual rendered frames become a single portrait composition.
        for i in (0,2,1):
            x=mix(540+(i-1)*390-160,235,p) if i==1 else 540+(i-1)*(390+260*p)-160
            w=mix(320,610,p) if i==1 else 320*(1-.12*p)
            y=mix(770+abs(i-1)*65,575,p) if i==1 else 835+70*p
            pic=asset(('diagram','kinetic','orbit')[i],min(89,int(t*60)))
            card(im,pic,x,y,w,stroke=LIME if i==1 else None)
        d=ImageDraw.Draw(im)
        # A real edit's frame strip supplies the visual rule for later cuts.
        for i in range(12):
            x=170+i*62;d.rectangle((x,1580,x+48,1591),fill=LIME if i<=int(t*4) else '#35403d')
        footer(im,'CLIPS  /  CAPTIONS  /  MOTION',0)
    elif k==1:
        text(im,'Make words land.',385,80)
        text(im,'Captions with a rhythm.',485,43,MUTED)
        card(im,asset('kinetic',min(89,int(t*60))),235,570,610)
        # The source caption stays anchored while the typography becomes the hero.
        if t>.85:
            p=ease((t-.85)/.35); y=mix(1410,1361,p)
            d=ImageDraw.Draw(im);d.rounded_rectangle((170,int(y-65),910,int(y+65)),25,fill=LIME)
            text(im,'Make ideas visible',y,64,INK,weight=600)
        footer(im,'WORD-TIMED CAPTIONS',1)
    elif k==2:
        text(im,'Give ideas motion.',385,78)
        idx=min(2,int(t/1.2));kind=('orbit','diagram','kinetic')[idx]
        tt=t-idx*1.2
        card(im,asset(kind,min(89,int(tt*60))),235,555,610)
        text(im,('Orbit','Diagram','Kinetic type')[idx],485,43,LIME)
        # Contact-sheet fragments slide in opposite directions around the read.
        for j,other in enumerate(('diagram','orbit')):
            yy=1070+j*280;xx=(-120 if j==0 else 940)+(1-ease(tt/.4))*( -220 if j==0 else 220)
            card(im,asset(other,70),xx,yy,260)
        footer(im,'10 ANIMATED VISUAL BEATS',2)
    elif k==3:
        text(im,'Change the feeling.',385,76,INK)
        idx=min(2,int(t/1.2)); mode=('flow','night','flow')[idx]
        if idx==2:
            pic=Image.open(ROOT/'docs/punch_english.jpg').convert('RGB');pic=pic.crop((pic.width//4,0,pic.width//2,pic.height-26))
        else:pic=demo(mode,min(146,int((t+3)*12.5)))
        card(im,pic,235,555,610,stroke='#c3c8ba')
        text(im,('Flow','Night','Punch')[idx],485,44,'#4b5b42')
        for j,col in enumerate(('#ede1c5','#0e1530','#cffb54')):
            x=430+j*100;ImageDraw.Draw(im).ellipse((x,1610,x+48,1658),fill=col,outline=INK,width=3 if j==idx else 1)
        footer(im,'15 OVERLAY THEMES',3,True)
    elif k==4:
        text(im,'Local. Open source.',385,78)
        text(im,'Your edit stays yours.',485,43,MUTED)
        # An editorial illustration of the actual file-based workflow, not an app UI.
        d=ImageDraw.Draw(im);d.rounded_rectangle((140,660,940,1380),28,fill='#1b2324',outline='#40504a',width=2)
        labels=[('01','Your clips','source.mp4'),('02','Your timing','timeline.js'),('03','Your result','reel.mp4')]
        for j,(n,a,b) in enumerate(labels):
            yy=770+j*210;p=ease((t-j*.42)/.55)
            d.rounded_rectangle((190,yy-43,190+int(700*p),yy+80),14,fill='#2b3932')
            d.text((215,yy-15),n,font=font(32),fill=LIME)
            d.text((295,yy-24),a,font=font(46),fill=WHITE)
            d.text((295,yy+40),b,font=font(29),fill=MUTED)
        text(im,'1080 × 1920',1510,40,LIME)
        footer(im,'BUILT FOR REELS & SHORTS',4)
    else:
        im=base();d=ImageDraw.Draw(im)
        p=ease(t/.65);y=mix(730,675,p)
        d.rounded_rectangle((470,int(y-170),610,int(y-30)),32,fill=LIME)
        d.polygon([(518,int(y-137)),(518,int(y-63)),(570,int(y-100))],fill=INK)
        text(im,'Reel Kit',y+90,130,weight=500)
        text(im,'Your footage. Your ideas.',y+235,44,MUTED)
        text(im,'Your edit.',y+300,44,WHITE)
        d.rounded_rectangle((154,1250,926,1356),53,fill=LIME)
        text(im,'github.com/Hevarh1/reel-kit',1303,41,INK,weight=550)
        text(im,'MAKE YOUR NEXT REEL',1480,28,MUTED)
    return im

CUTS=[3.6,7.2,10.8,14.4,18.0]
def frame(t):
    k=sum(t>=v for v in CUTS);start=0 if k==0 else CUTS[k-1]
    out=scene(k,t-start)
    # Cinetic's actual moving-band compositor: image rows become the cut.
    if k and t-start<.25:
        old=scene(k-1,3.6-.001)
        out=Image.fromarray(fx.bands(np.array(old),np.array(out),(t-start)/.25,cuts=[540,1080,1500],order=[.3,0,.6,1],lag=.35,direction=-1,blur=12))
    return out

def sound():
    rate=48000;n=round(DURATION*rate)
    data=subprocess.check_output(['ffmpeg','-v','error','-ss','1.323028','-i',str(HERE/'audio/resonance.mp3'),'-t',str(DURATION),'-ar',str(rate),'-ac','2','-f','f32le','-'])
    music=np.frombuffer(data,np.float32).reshape(-1,2).copy()[:n]
    if len(music)<n:music=np.pad(music,((0,n-len(music)),(0,0)))
    effects=np.zeros((n,2),np.float32);rng=np.random.default_rng(23)
    for at in [0]+CUTS:
        length=int(.32*rate);tt=np.arange(length)/rate
        click=.13*np.sin(2*np.pi*(180*tt+22*(1-np.exp(-tt*35))))*np.exp(-tt*20)
        air=rng.normal(0,.025,length)*np.exp(-tt*17)
        pulse=click+air;ix=round(at*rate);effects[ix:ix+length]+=pulse[:min(length,n-ix),None]
    fade=np.minimum(1,np.arange(n)/2400)*np.minimum(1,(n-np.arange(n))/48000)
    music*=fade[:,None]
    mixed=music*.78+effects
    for name,arr in [('effects.wav',effects),('mix.wav',mixed)]:
        with wave.open(str(HERE/'audio'/name),'wb') as f:
            f.setnchannels(2);f.setsampwidth(2);f.setframerate(rate);f.writeframes((np.clip(arr,-1,1)*32767).astype('<i2').tobytes())

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--proof',action='store_true');ap.add_argument('--stills',action='store_true');a=ap.parse_args()
    out=HERE/'output';out.mkdir(exist_ok=True)
    if a.stills:
        times=[1.8,5.3,8.9,12.8,16.2,20.0];sheet=Image.new('RGB',(1080,640))
        for i,t in enumerate(times):
            im=frame(t);im.save(out/f'frame-{t:.1f}.png');sheet.paste(im.resize((180,320)),(i%6*180,0))
        sheet.crop((0,0,1080,320)).save(out/'contact-sheet.jpg')
    else:
        duration=7.2 if a.proof else DURATION;size=(540,960) if a.proof else (W,H)
        target=out/('proof.mp4' if a.proof else 'picture.mp4')
        cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{size[0]}x{size[1]}','-framerate',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,setsar=1','-c:v','libx264','-threads','4','-preset','fast','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',str(target)]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for n in range(round(duration*FPS)):
            im=frame(n/FPS)
            if a.proof:im=im.resize(size,Image.Resampling.LANCZOS)
            p.stdin.write(im.tobytes())
            if n%180==0:print('frame',n,'/',round(duration*FPS),flush=True)
        p.stdin.close()
        if p.wait():raise RuntimeError('FFmpeg render failed')
        sound()
        print(target,flush=True)
