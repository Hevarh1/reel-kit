"""Delivery check for a finished reel: the "before handing over" list as a script. Needs ffmpeg + ffprobe, Python 3.8+ (no packages).
   python3 qa/check.py final_reel.mp4 [--fps 30000/1001] [--frames N] [--clean clean_video.mp4] [--sheet safe.jpg [--times 1 4 8]]
   --frames  frame count of the clean cut (the reel must have exactly as many)
   --clean   the clean video without graphics: proves the overlay is on frame 0 (the cover frame)
   --sheet   writes a contact sheet with the platform-covered zones shaded red (top 220 px, bottom 420 px, right edge
             x > 940 between y 900 and 1500) so you can see what the app's buttons and caption will sit on
   Prints PASS / WARN / FAIL per check and exits 1 when anything FAILs. WARN rows are things to look at, not errors.
   Black frames, frozen frames and long silences are reported as WARN: a talking head with a hand over the lens or a
   deliberate pause is legitimate, so a human decides."""
import subprocess,json,re,sys,os,argparse,tempfile
from fractions import Fraction
ap=argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--fps',default='30000/1001'); ap.add_argument('--frames',type=int)
ap.add_argument('--clean'); ap.add_argument('--sheet'); ap.add_argument('--times',type=float,nargs='*')
a=ap.parse_args(); rows=[]
def row(level,name,detail): rows.append((level,name,detail))
def run(cmd): return subprocess.run(cmd,capture_output=True,text=True)
if not os.path.exists(a.video): sys.exit('no such file: '+a.video)
pr=run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',a.video])
if pr.returncode: sys.exit('ffprobe failed: '+pr.stderr.strip()[:300])
J=json.loads(pr.stdout); V=next((s for s in J['streams'] if s['codec_type']=='video'),None); A=next((s for s in J['streams'] if s['codec_type']=='audio'),None)
dur=float(J['format'].get('duration') or 0)
# ---- one decode of the file feeds every measurement below (frame count, black, freeze, loudness, silence) ----
fc=[]; maps=[]; log=''; counted=None
if V: fc.append('[0:v:0]split[b][f];[b]blackdetect=d=0.2:pix_th=0.10[bo];[f]freezedetect=n=-60dB:d=1.5[fo]'); maps+=['-map','[bo]','-f','null','-','-map','[fo]','-f','null','-']
if A: fc.append('[0:a:0]asplit[e][s];[e]ebur128=peak=true[eo];[s]silencedetect=n=-50dB:d=1.0[so]'); maps+=['-map','[eo]','-f','null','-','-map','[so]','-f','null','-']
if fc:
    scan=run(['ffmpeg','-nostats','-progress','pipe:1','-i',a.video,'-filter_complex',';'.join(fc)]+maps); log=scan.stderr
    if V and scan.returncode==0:
        fr=re.findall(r'^frame=\s*(\d+)',scan.stdout,re.M); counted=int(fr[-1]) if fr else None
if V and counted is None:   # the pass did not report a count: fall back to a counting decode
    c=run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','json',a.video])
    try: counted=int(json.loads(c.stdout)['streams'][0]['nb_read_frames'])
    except Exception: counted=None
# ---- picture ----
if not V: row('FAIL','video stream','none')
else:
    w,h=V['width'],V['height']; row('PASS' if (w,h)==(1080,1920) else 'FAIL','size',f'{w}x{h} (want 1080x1920)')
    fps=Fraction(V['r_frame_rate']); row('PASS' if abs(float(fps)-float(Fraction(a.fps)))<.01 else 'FAIL','frame rate',f'{float(fps):.3f} (want {float(Fraction(a.fps)):.3f})')
    row('PASS' if V['codec_name']=='h264' and V.get('pix_fmt')=='yuv420p' else 'FAIL','codec',f"{V['codec_name']} {V.get('pix_fmt')} (want h264 yuv420p)")
    n=int(counted or V.get('nb_frames') or 0)
    if a.frames is not None: row('PASS' if n==a.frames else 'FAIL','frame count',f'{n} (clean cut has {a.frames})')
    else: row('WARN','frame count',f'{n}; pass --frames N to compare with the clean cut')
    if V.get('color_space') not in (None,'bt709') or V.get('color_range') not in (None,'tv'): row('WARN','colour tags',f"{V.get('color_space')} / {V.get('color_range')} (the kit writes bt709, limited range)")
# ---- sound ----
if not A: row('FAIL','audio stream','none')
else:
    row('PASS' if A['codec_name']=='aac' and int(A['sample_rate'])==48000 else 'FAIL','audio',f"{A['codec_name']} {A['sample_rate']} Hz (want aac 48000)")
    m=re.search(r'Integrated loudness:\s*I:\s*(-?[\d.]+) LUFS',log); tp=re.search(r'True peak:\s*Peak:\s*(-?[\d.]+) dBFS',log)
    if m:
        I=float(m.group(1)); row('PASS' if -15.5<=I<=-12.5 else 'WARN','loudness',f'{I:.1f} LUFS (the kit aims for about -14)')
    else: row('WARN','loudness','could not be measured')
    if tp:
        P=float(tp.group(1)); row('PASS' if P<=-0.9 else 'WARN','true peak',f'{P:.1f} dBTP (the mix limiter sits at -1)')
    sil=re.findall(r'silence_start: (-?[\d.]+)',log)
    row('WARN' if sil else 'PASS','silence >1 s',('from '+', '.join(f'{float(x):.1f}s' for x in sil[:6])) if sil else 'none')
# ---- picture problems (heuristics, so WARN) ----
if V:
    bl=re.findall(r'black_start:([\d.]+)',log)
    row('WARN' if bl else 'PASS','black frames',('at '+', '.join(f'{float(x):.1f}s' for x in bl[:6])) if bl else 'none')
    fz=re.findall(r'freeze_start: ([\d.]+)',log)
    row('WARN' if fz else 'PASS','frozen picture >1.5 s',('at '+', '.join(f'{float(x):.1f}s' for x in fz[:6])) if fz else 'none')
    if dur>0 and dur<3: row('WARN','length',f'{dur:.1f} s')
    # frame 0: the overlay must already be there (cover frame)
    if a.clean:
        def g0(f):
            r=subprocess.run(['ffmpeg','-v','error','-i',f,'-frames:v','1','-vf','scale=270:480,format=gray','-f','rawvideo','-'],capture_output=True); return r.stdout
        x,y=g0(a.video),g0(a.clean)
        if len(x)!=270*480 or len(y)!=270*480: row('WARN','frame 0','could not read frame 0 of both files')
        else:
            d=sum(1 for p,q in zip(x,y) if abs(p-q)>24); row('PASS' if d>=130 else 'FAIL','frame 0 has graphics',f'{d} of {270*480} pixels differ from the clean video (need at least 130 = 0.1%)')
    else: row('WARN','frame 0 has graphics','pass --clean clean_video.mp4 to check')
w=max(len(r[1]) for r in rows)
for l,n,d in rows: print(f'{l:4}  {n:<{w}}  {d}')
bad=sum(1 for r in rows if r[0]=='FAIL'); print(f"\n{bad} FAIL, {sum(1 for r in rows if r[0]=='WARN')} WARN, {sum(1 for r in rows if r[0]=='PASS')} PASS")
# ---- safe-zone contact sheet ----
if a.sheet and V:
    T=a.times or [round(dur*k,2) for k in (.1,.3,.5,.7,.9)]
    shade="drawbox=x=0:y=0:w=iw:h=220:color=red@0.28:t=fill,drawbox=x=0:y=1500:w=iw:h=420:color=red@0.28:t=fill,drawbox=x=940:y=900:w=140:h=600:color=red@0.28:t=fill,scale=324:-2"
    cmd=['ffmpeg','-y','-v','error']
    for t in T: cmd+=['-ss',str(t),'-i',a.video]
    cmd+=['-filter_complex',';'.join(f'[{i}:v]{shade}[s{i}]' for i in range(len(T)))+';'+''.join(f'[s{i}]' for i in range(len(T)))+f'hstack=inputs={len(T)}[o]','-map','[o]','-frames:v','1','-update','1',a.sheet]
    r=run(cmd); print('safe-zone sheet:',a.sheet if r.returncode==0 else 'failed: '+r.stderr.strip()[-200:])
sys.exit(1 if bad else 0)
