"""Original Sorani motion film using Reel Kit's Cinetic Studio integration.
All paths, particles, masks and camera poses are evaluated from absolute time.
"""
import argparse
from functools import lru_cache
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workflows/motion'))
import studio
studio.load_engine()
import cv2 as cv
import numpy as np
import skia as sk
import stage
import fx
import motion_text

HERE=Path(__file__).resolve().parent
W,H,FPS,SECONDS=1080,1920,60,20
PAPER='#f8f5ed';INK='#121a2d';BLUE='#1748ea';DEEP='#071a65';CORAL='#ff653d';PALE='#82cced'
CUTS=[3.2,4.0,6.4,9.6,12.8,16.0]

def rgb(h):return tuple(bytes.fromhex(h.lstrip('#')))
def color(h,alpha=1):return sk.ColorSetARGB(round(max(0,min(1,alpha))*255),*rgb(h))
def paint(h,alpha=1,stroke=0,blur=0):
    p=sk.Paint(AntiAlias=True,Color=color(h,alpha))
    if stroke:
        p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(stroke);p.setStrokeCap(sk.Paint.kRound_Cap)
    if blur:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,blur))
    return p
def smooth(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)));return x*x*(3-2*x)
def arrive(t,a,b):return 1-(1-max(0,min(1,(t-a)/(b-a))))**4
def mix(a,b,p):return a+(b-a)*p

@lru_cache(None)
def line(text,weight=500):
    latin=not motion_text.has_joined_script(text)
    return motion_text.shape(studio.FONT if latin else studio.KURDISH_FONT,text,
        axes={'wght':weight,**({'opsz':32} if latin else {})},direction='ltr' if latin else 'rtl',language='en' if latin else 'ckb')

def text(c,content,x,y,size,fill=INK,weight=500,alpha=1):
    run=line(content,weight).place(size,x,y,align=.5,center_ink=True)
    c.drawPath(run.path,paint(fill,alpha))
    return run

@lru_cache(None)
def paper_image():
    rng=np.random.default_rng(116)
    base=np.array(rgb(PAPER),np.int16)
    grain=rng.normal(0,.65,(H,W,1))
    arr=np.clip(base+grain,0,255).astype(np.uint8)
    return sk.Image.fromarray(np.dstack([arr,np.full((H,W),255,np.uint8)]),colorType=sk.kRGBA_8888_ColorType)

def ground(c,dark=False):
    if dark:c.clear(color(DEEP))
    else:c.drawImage(paper_image(),0,0)

def mark(c,x,y,size,fill=BLUE,alpha=1):
    # Original promotional play mark, grown from the portrait canvas.
    p=sk.Path();p.moveTo(-.32,-.44);p.cubicTo(-.39,-.48,-.44,-.44,-.44,-.34)
    p.lineTo(-.44,.34);p.cubicTo(-.44,.44,-.39,.48,-.32,.44)
    p.lineTo(.42,.06);p.quadTo(.53,0,.42,-.06);p.close()
    c.save();c.translate(x,y);c.scale(size,size);c.drawPath(p,paint(fill,alpha));c.restore()

def brand(c,fill=INK,alpha=1):
    text(c,'Reel Kit',540,265,60,fill,weight=550,alpha=alpha)

def ink_word(c,word,t,size=245,y=900):
    run=line(word,590).place(size,540,y,align=.5,center_ink=True)
    c.save()
    # The whole already-shaped run has one physical pose.
    lift=0
    if word=='جووڵە':
        age=max(0,t-4.0);lift=-26*math.exp(-age*3.5)*math.sin(age*13)
    c.translate(0,lift)
    if word=='بیرۆکە' and t<1.15:
        c.drawPath(run.path,paint(DEEP,.65,stroke=1.8))
        left,top,right,bottom=run.ink
        p=arrive(t,-.015,1.1)
        c.clipRect(sk.Rect.MakeLTRB(right-(right-left)*p-2,top-18,right+18,bottom+18))
    c.drawPath(run.path,paint(DEEP,.13,stroke=5,blur=8))
    p=paint(BLUE)
    p.setShader(sk.GradientShader.MakeLinear([(220,750),(830,1100)],[color(DEEP),color(BLUE),color('#508af3')],[0,.52,1]))
    c.drawPath(run.path,p)
    # Thin dry-brush channels stay clipped to the actual joined outline.
    c.save();c.clipPath(run.path,doAntiAlias=True)
    for i in range(23):
        yy=770+i*12
        path=sk.Path();path.moveTo(140,yy)
        path.cubicTo(330,yy+12*math.sin(i),650,yy-8,940,yy+7)
        c.drawPath(path,paint('#9ed8ff',.09,stroke=1.1))
    c.restore();c.restore()
    return run

def contour(c,t,y=1120,amount=1,fill=BLUE):
    path=sk.Path();path.moveTo(225,y)
    bend=40+25*math.sin(t*1.9)
    path.cubicTo(410,y+bend*amount,650,y-bend*amount,850,y-8)
    c.drawPath(path,paint(fill,.9,stroke=5))
    p=max(0,min(1,amount))
    c.drawCircle(225+(850-225)*p,y+math.sin(p*math.pi)*bend*.25,10,paint(CORAL))

def ribbon(c,t,index,colors):
    phase=t*.62+index*.95
    points=[]
    for i in range(65):
        u=i/64
        x=540+385*math.sin(u*5.5+phase)+115*math.sin(u*11.5-phase*.7+index)
        y=-260+2440*u
        width=46+70*(.5+.5*math.sin(u*8+phase+index))
        points.append((x,y,width))
    left=[];right=[]
    for i,(x,y,w) in enumerate(points):
        a=points[max(0,i-1)];b=points[min(64,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy) or 1
        nx,ny=-dy/length,dx/length
        left.append((x+nx*w,y+ny*w));right.append((x-nx*w,y-ny*w))
    path=sk.Path();path.moveTo(*left[0])
    for p in left[1:]:path.lineTo(*p)
    for p in reversed(right):path.lineTo(*p)
    path.close()
    c.drawPath(path,paint('#000000',.16,blur=18))
    p=paint(colors[0]);p.setShader(sk.GradientShader.MakeLinear([(180,0),(900,1700)],[color(x) for x in colors]))
    c.drawPath(path,p)
    edge=sk.Path();edge.moveTo(*left[0])
    for point in left[1:]:edge.lineTo(*point)
    c.drawPath(edge,paint(colors[-1],.55,stroke=2))

def artwork(c,t,rect,look='cobalt',label=False):
    x,y,w,h=rect;c.save()
    clip=sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x,y,w,h),min(28,w*.04),min(28,w*.04))
    c.clipRRect(clip,doAntiAlias=True)
    c.translate(x,y);c.scale(w/W,h/H)
    palettes={
        'cobalt':(DEEP,[(DEEP,BLUE,PALE),('#1748ea','#2469ff','#8dcef1'),('#bb2f28',CORAL,'#ffcf91')]),
        'coral':('#ffefe0',[('#e45035',CORAL,'#ffb07b'),('#1642b0',BLUE,'#91b8fa'),('#f6b076','#ffe2b4','#fff4df')]),
        'noir':('#11182b',[('#151f38','#314466','#99a6b7'),('#253453','#62738d','#d6e3e8'),('#14264e','#3157a0','#a8c6ea')]),
    }
    bg,colors=palettes[look];c.drawRect(sk.Rect.MakeWH(W,H),paint(bg))
    for i,cols in enumerate(colors):ribbon(c,t+i*.2,i,cols)
    # Detail lines echo the opening underline; this is the actual generated film.
    for i in range(7):
        path=sk.Path();path.moveTo(70,220+i*29)
        path.cubicTo(420,170+i*35,650,400+i*15,1040,260+i*26)
        c.drawPath(path,paint('#c4e7ff',.14,stroke=1.4))
    if label:text(c,'ڤیدیۆ',540,960,245,'#ffffff',weight=580)
    c.restore()

@lru_cache(None)
def ink_transfer():
    masks=[]
    for content in ('بیرۆکە','جووڵە'):
        surface=sk.Surface(1000,600);c=surface.getCanvas();c.clear(sk.ColorTRANSPARENT)
        c.translate(-40,-600)
        run=line(content,590).place(245,540,900,align=.5,center_ink=True)
        c.drawPath(run.path,paint('#ffffff'))
        rgba=surface.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
        masks.append(rgba[:,:,3].astype(np.float32)/255)
    return fx.Transfer(*masks,count=28000,seed=73,bend=(-70,-165),spread=28,stagger=.20)

def transfer_plate(t):
    p=smooth(t,3.2,4.0);mask=ink_transfer().at(p,sigma=1.05,gain=1.25)
    y,x=np.indices(mask.shape,dtype=np.float32)
    gradient=np.clip((x/1000*.7+y/600*.3),0,1)[:,:,None]
    a=np.array(rgb(DEEP),np.float32);b=np.array(rgb(BLUE),np.float32)
    pigment=np.rint(a+(b-a)*gradient).astype(np.uint8)
    if .12<p<.88:
        rim=np.exp(-((x/1000-(1-p))/.22)**2)*math.sin(p*math.pi)
        pigment=np.rint(pigment*(1-rim[:,:,None]*.55)+np.array(rgb(CORAL))*(rim[:,:,None]*.55)).astype(np.uint8)
    rgba=np.dstack((np.rint(pigment*mask[:,:,None]).astype(np.uint8),np.rint(mask*255).astype(np.uint8)))
    # fx returns premultiplied masks; mark the image accordingly when drawing.
    return sk.Image.fromarray(rgba,colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kPremul_AlphaType)

def idea(c,t):
    ground(c);brand(c)
    text(c,'بیرۆکەکەت بنووسە' if t<4.0 else 'بیرۆکەکەت دەجووڵێت',540,590,82,INK)
    if 3.2<=t<4.0:c.drawImage(transfer_plate(t),40,600)
    else:
        word='بیرۆکە' if t<3.2 else 'جووڵە'
        c.save();c.translate(540,900)
        p=arrive(t,-.1,.65);c.scale(.95+.05*p,.95+.05*p);c.translate(-540,-900)
        ink_word(c,word,t);c.restore()
    contour(c,t,y=1125,amount=arrive(t,.05,1.1))
    # Ink droplets detach from the same curve and prepare the next gate.
    for i in range(8):
        age=t-.22-i*.09
        if 0<age<1.4:
            x=230+i*86+math.sin(age*4+i)*14;y=1150-110*math.sin(age/1.4*math.pi)
            c.drawCircle(x,y,(3+i%3)*math.sin(age/1.4*math.pi),paint(CORAL,.65))
    if t>5.2:
        p=smooth(t,5.2,6.4)
        path=sk.Path();path.addRoundRect(sk.Rect.MakeXYWH(170,565,740,1050),28,28)
        measure=sk.PathMeasure(path,False);partial=sk.Path()
        measure.getSegment(0,measure.getLength()*p,partial,True)
        c.drawPath(partial,paint(BLUE,.24,stroke=2))

def canvas_shot(c,t):
    ground(c);brand(c)
    text(c,'دەق، ڕەنگ، جووڵە',540,400,83,INK)
    p=arrive(t,6.4,7.05)
    w=mix(200,740,p);h=mix(240,1050,p);y=mix(810,560,p)
    c.drawRoundRect(sk.Rect.MakeXYWH(540-w/2+14,y+22,w,h),28,28,paint(DEEP,.13,blur=24))
    artwork(c,t,(540-w/2,y,w,h),'cobalt',True)

def language_shot(c,t):
    # Match the same moving artwork as its portrait gate expands to the canvas.
    p=arrive(t,9.6,10.1)
    w=mix(740,W,p);h=mix(1050,H,p);y=mix(560,0,p)
    ground(c);artwork(c,t,(540-w/2,y,w,h),'cobalt')
    # Protect a single reading area while the material moves around it.
    c.drawRect(sk.Rect.MakeWH(W,H),paint(DEEP,.28*p))
    brand(c,'#ffffff')
    q=arrive(t,9.7,10.15)
    text(c,'بە کوردی',540,860+18*(1-q),166,'#ffffff',weight=550,alpha=q)
    text(c,'وشەکانت، بە جووڵە',540,1095,70,'#dcecff',weight=450,alpha=q)
    path=sk.Path();path.moveTo(355,1002);path.quadTo(540,1048,725,1002)
    c.drawPath(path,paint(CORAL,q,stroke=7))

def styles_shot(c,t):
    ground(c);brand(c)
    text(c,'بە شێوازی خۆت',540,580,111,INK)
    age=t-12.8
    for i,(look,caption) in enumerate((('coral','ڕەنگین'),('cobalt','ڕوون'),('noir','تاریک'))):
        p=arrive(age,i*.1,i*.1+.6)
        x=132+i*282;y=840+(1-p)*140+(i-1)*34
        w=250;h=540
        c.save();c.translate(x+w/2,y+h/2);c.rotate((i-1)*-5*p);c.translate(-x-w/2,-y-h/2)
        c.drawRoundRect(sk.Rect.MakeXYWH(x+8,y+14,w,h),14,14,paint(DEEP,.10,blur=15))
        artwork(c,t,(x,y,w,h),look)
        c.restore()
        text(c,caption,x+w/2,1510,44,INK,alpha=p)
    contour(c,t,y=1630,amount=1)

def ending(c,t):
    ground(c)
    p=arrive(t,16,16.8)
    # The three film gates compress into the final triangular silhouette.
    if t<16.85:
        c.saveLayerAlpha(None,round(255*(1-smooth(t,16.6,16.85))))
        for i,look in enumerate(('coral','cobalt','noir')):
            x=mix(132+i*282,470,p);y=mix(840+(i-1)*34,665,p)
            w=mix(250,140,p);h=mix(540,140,p)
            c.save();c.translate(x+w/2,y+h/2);c.rotate((i-1)*-5*(1-p));c.translate(-x-w/2,-y-h/2)
            artwork(c,t,(x,y,w,h),look);c.restore()
        c.restore()
    mark(c,540,765,190,BLUE,alpha=arrive(t,16.35,16.85))
    q=arrive(t,16.5,17.1)
    text(c,'Reel Kit',540,1000+30*(1-q),160,INK,weight=520,alpha=q)
    text(c,'بیرۆکەت بکە بە ڤیدیۆ',540,1180,79,INK,weight=500,alpha=q)
    path=sk.Path();path.moveTo(350,1290);path.cubicTo(475,1316,610,1268,730,1290)
    c.drawPath(path,paint(CORAL,q,stroke=5))
    text(c,'github.com/Hevarh1/reel-kit',540,1450,39,BLUE,weight=450,alpha=q)

def scene(t,frame):
    surface=sk.Surface(W,H);c=surface.getCanvas()
    if t<6.4:idea(c,t)
    elif t<9.6:canvas_shot(c,t)
    elif t<12.8:language_shot(c,t)
    elif t<16:styles_shot(c,t)
    else:ending(c,t)
    out=surface.makeImageSnapshot().toarray(colorType=sk.kRGB_888x_ColorType)[:,:,:3].copy()
    if 6.4<=t<6.75:
        old=sk.Surface(W,H);idea(old.getCanvas(),6.3999)
        previous=old.makeImageSnapshot().toarray(colorType=sk.kRGB_888x_ColorType)[:,:,:3].copy()
        out=fx.split(previous,out,(t-6.4)/.35,axis='x',pivot=.5,bend=.2,roll=.2)
    # One authored band handoff connects the ink world to style variations.
    if 12.8<=t<13.12:
        old=sk.Surface(W,H);language_shot(old.getCanvas(),12.8)
        previous=old.makeImageSnapshot().toarray(colorType=sk.kRGB_888x_ColorType)[:,:,:3].copy()
        out=fx.bands(previous,out,(t-12.8)/.32,cuts=[650,1100,1480],order=[.25,0,.5,1],lag=.35,direction=-1,blur=20)
    return out

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--proof',action='store_true');parser.add_argument('--stills',action='store_true');parser.add_argument('--out')
    args=parser.parse_args();out=HERE/'exports';out.mkdir(exist_ok=True)
    if args.stills:
        times=[.8,2.5,3.65,4.8,7.7,10.8,14.4,18.3];tiles=[]
        for t in times:
            im=scene(t,round(t*FPS));cv.imwrite(str(out/f'still-{t:.2f}.png'),cv.cvtColor(im,cv.COLOR_RGB2BGR))
            tile=cv.resize(im,(270,480),interpolation=cv.INTER_AREA);tiles.append(tile)
        sheet=np.concatenate([np.concatenate(tiles[:4],axis=1),np.concatenate(tiles[4:],axis=1)],axis=0)
        cv.imwrite(str(out/'storyboard.jpg'),cv.cvtColor(sheet,cv.COLOR_RGB2BGR))
    else:
        width,height=(540,960) if args.proof else (W,H)
        draw=lambda t,i:cv.resize(scene(t,i),(width,height),interpolation=cv.INTER_AREA) if args.proof else scene(t,i)
        target=out/(args.out or ('proof.mp4' if args.proof else 'picture.mp4'))
        stage.render(draw,target,SECONDS,width=width,height=height,fps=FPS,samples=1 if args.proof else 2,
                     shutter=.36,cuts=[round(t*FPS) for t in CUTS],threads=3,crf=16,
                     check=lambda i:print(f'{i}/{round(SECONDS*FPS)}',flush=True))
        print(target,flush=True)

if __name__=='__main__':main()
