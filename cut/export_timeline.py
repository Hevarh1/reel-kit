"""Write the approved cut as an EDL (CMX3600) so you can open it in DaVinci Resolve, Premiere or Final Cut and finish by hand.
   python3 export_timeline.py source.mov cuts.json out.edl [--fps 30000/1001] [--title reel] [--reel A001] [--source-tc 0]
   cuts.json is the file bounds.py writes: [[start_frame, end_frame], ...] in frames of the source (end exclusive).
   Every event carries picture and sound (channel B) and has a "FROM CLIP NAME" comment, so editors relink the source by name.
   29.97 and 59.94 fps are written as drop-frame timecode, other rates as non-drop. The record side starts at 01:00:00:00.
   --source-tc  timecode (in frames) at which the source file starts; leave 0 unless the camera file carries timecode.
   NOT tested in an editor yet: import it into a scratch project first and check the first and last cut."""
import json,argparse,os
from fractions import Fraction
ap=argparse.ArgumentParser(); [ap.add_argument(x) for x in ('src','cuts','out')]; ap.add_argument('--fps',default='30000/1001'); ap.add_argument('--title',default='reel')
ap.add_argument('--reel',default='AX'); ap.add_argument('--source-tc',type=int,default=0)
a=ap.parse_args(); FR=Fraction(a.fps); NOM=round(float(FR)); DROP=abs(float(FR)-NOM)>.001 and NOM in (30,60)
def tc(n):
    """frame number -> timecode string (drop-frame when the rate is 29.97 / 59.94)"""
    if DROP:
        d=2 if NOM==30 else 4; per10=NOM*600-d*9; per1=NOM*60-d
        D,M=divmod(n,per10); n+=d*9*D+(d*((M-d)//per1) if M>d else 0)
    f=n%NOM; s=n//NOM
    return f'{s//3600:02d}:{s//60%60:02d}:{s%60:02d}{";" if DROP else ":"}{f:02d}'
REC0=6*(NOM*600-(2 if NOM==30 else 4)*9) if DROP else 3600*NOM   # frame number of 01:00:00:00
C=json.load(open(a.cuts)); rec=REC0; name=os.path.basename(a.src); lines=[f'TITLE: {a.title}',f'FCM: {"DROP" if DROP else "NON-DROP"} FRAME','']
for n,(s,e) in enumerate(C,1):
    if e<=s: raise SystemExit(f'cut {n} is empty: {s}-{e}')
    d=e-s; lines+=[f'{n:03d}  {a.reel:<8} B     C        {tc(a.source_tc+s)} {tc(a.source_tc+e)} {tc(rec)} {tc(rec+d)}',f'* FROM CLIP NAME: {name}','']; rec+=d
open(a.out,'w').write('\n'.join(lines)); print(f'wrote {a.out}: {len(C)} events, {rec-REC0} frames ({(rec-REC0)/float(FR):.2f} s)')
