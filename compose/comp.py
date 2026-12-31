"""Composite one part: speaker video (with sub-pixel zoom/shift from xform.json) + transparent graphics layer.
   python3 comp.py --video clean.mp4 --rgb g0_rgb.mp4 --alpha g0_a.mp4 --xform xform.json --f0 0 --f1 773 --out e0.mp4 [--fps 30000/1001]
   The layer files must start exactly at frame f0 (render the same frame ranges you composite).
   Works with ffmpeg 4.4+. Then: ffmpeg -f concat -safe 0 -i list.txt -c copy video.mp4

   Two things this script does on purpose:
   * layer files are plain inputs with NO -ss and NO concat demuxer: seeking a concat-demuxer input can drop
     about the first second of the overlay.
   * zoom uses the perspective filter with per-frame expressions (variable `on` = output frame number) and cubic
     interpolation. scale/crop/overlay with integer positions moves in whole pixels and shimmers on slow zooms."""
import subprocess,sys,json,argparse
from fractions import Fraction
ap=argparse.ArgumentParser()
for k in ('video','rgb','alpha','xform','out'): ap.add_argument('--'+k,required=True)
ap.add_argument('--f0',type=int,required=True); ap.add_argument('--f1',type=int,required=True); ap.add_argument('--fps',default='30000/1001')
ap.add_argument('--size',default='1080x1920'); ap.add_argument('--centre',default='525,600',help='zoom centre, must match graphics/shot.py')
ap.add_argument('--crf',default='17'); ap.add_argument('--preset',default='medium')
ap.add_argument('--warp-all',action='store_true',help='run the zoom filter on every frame, moving or not: same picture, slower (for comparison)')
a=ap.parse_args(); FPS=float(Fraction(a.fps)); W,H=map(int,a.size.split('x')); CX,CY=map(float,a.centre.split(','))
S=a.f0/FPS; D=(a.f1-a.f0)/FPS; X=json.load(open(a.xform)); T=f'({S:.6f}+on/{FPS:.6f})'
def ex(i0,i1,base):
    parts=[]
    for seg in X:
        s,e=seg[0],seg[1]; v0,v1=seg[i0],seg[i1]
        if e<=S-0.1 or s>=S+D+0.1 or (v0==base and v1==base): continue
        p=f"(({T}-{s})/({e}-{s}))"; sm=f"({p}*{p}*(3-2*{p}))"
        parts.append(f"between({T},{s},{e}-0.0001)*({v0-base}+({v1-v0})*{sm})")
    return str(base)+''.join('+'+q for q in parts)
Z=ex(2,3,1); Y=ex(4,5,0)
x0=f"{CX}-{CX}/({Z})"; x1=f"{CX}+{W-CX}/({Z})"; y0=f"{CY}-({CY}+({Y}))/({Z})"; y2=f"{CY}+({H-CY}-({Y}))/({Z})"
# The warp is only needed while the picture is moving. Where it stands still, unzoomed and shifted down by a whole even
# number of pixels (or not at all), the warp would copy pixels one to one, so a crop does the same for a fraction of the work.
def still(n):
    """the whole even shift at output frame n, or None when the frame needs the warp. Same arithmetic as ex()."""
    t=S+(n+1)/FPS; z,y=1,0
    for s,e,z0,z1,y0,y1 in (seg[:6] for seg in X):
        if s<=t<=e-0.0001:
            p=(t-s)/(e-s); p=p*p*(3-2*p); z+=z0-1+(z1-z0)*p; y+=y0+(y1-y0)*p
    return int(y) if z==1 and 0<=y<H and y==int(y) and int(y)%2==0 else None
def runs(flags):
    """[(first,last)] of consecutive true flags"""
    out=[]
    for n,f in enumerate(flags):
        if f and out and out[-1][1]==n-1: out[-1][1]=n
        elif f: out.append([n,n])
    return out
N=a.f1-a.f0+12; Y_AT=[still(n) for n in range(N)]
# one frame either side of a change keeps the warp, so rounding at a segment edge cannot matter
Y_AT=[y if y is not None and all(Y_AT[m]==y for m in (max(0,n-1),min(N-1,n+1))) else None for n,y in enumerate(Y_AT)]
def switchable():
    """can this ffmpeg turn the perspective filter on and off by frame? (the T flag in its filter list)"""
    listed=subprocess.run(['ffmpeg','-hide_banner','-filters'],capture_output=True,text=True).stdout
    return any(l.split()[1:2]==['perspective'] and 'T' in l.split()[0] for l in listed.splitlines())
warp=''
if (Z,Y)!=('1','0'):
    if a.warp_all or not switchable(): Y_AT=[None]*N
    on='+'.join(f'between(n,{p},{q})' for p,q in runs([y is None for y in Y_AT])) or '0'
    warp=f",perspective=x0='{x0}':y0='{y0}':x1='{x1}':y1='{y0}':x2='{x0}':y2='{y2}':x3='{x1}':y3='{y2}':sense=source:eval=frame:interpolation=cubic:enable='{on}'"
    top=max((y for y in Y_AT if y),default=0)
    if top:
        down='+'.join(f'{v}*between(n,{p},{q})' for v in sorted({y for y in Y_AT if y}) for p,q in runs([y==v for y in Y_AT]))
        warp+=f",pad={W}:{H+top}:0:{top},fillborders=top={top}:mode=smear,crop={W}:{H}:0:'{top}-({down})'"
fc=(f"[0:v]fps={a.fps},format=yuv420p{warp}[v1];"
    f"[2:v]fps={a.fps},format=gray[fa];[1:v]fps={a.fps}[fr];[fr][fa]alphamerge[f];[v1][f]overlay=shortest=1,format=yuv420p[vo]")
cmd=['ffmpeg','-y','-v','error','-stats','-ss',f'{S:.5f}','-t',f'{D+0.3:.5f}','-i',a.video,'-i',a.rgb,'-i',a.alpha,
 '-filter_complex',fc,'-map','[vo]','-an','-frames:v',str(a.f1-a.f0),'-c:v','libx264','-preset',a.preset,'-crf',a.crf,'-g','30','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-video_track_timescale','30000',a.out]
sys.exit(subprocess.run(cmd).returncode)
