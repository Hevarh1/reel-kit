"""Render a long frame range as parts, as many at once as this machine can take.
   python3 parts.py <first_frame> <last_frame_exclusive> [--size 900] [--jobs auto|N] [--prefix g] [--only g1 g3] [--plan]
                    [--fps 30000/1001] [--dur seconds] [--blur N] [--shutter S]
   Frames [first, first+size) become <prefix>0, the next <prefix>1, and so on. Every part is the same
   `render.py F0 F1 tag` you would type by hand; --jobs only sets how many of them run at the same time, never where
   a part starts or ends. --jobs auto (the default) asks _machine.py: fast cores, free memory, a laptop without a
   fan, low power mode. REEL_JOBS=N overrides it.
   --only re-renders the named parts (after a text or graphic change). --plan prints the parts and stops.
   The last lines list each part with its frame range: composite the same ranges with compose/comp.py."""
import sys,os,subprocess,time,argparse
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from _machine import auto_jobs
ap=argparse.ArgumentParser(); ap.add_argument('f0',type=int); ap.add_argument('f1',type=int)
ap.add_argument('--size',type=int,default=900,help='frames per part'); ap.add_argument('--jobs',default='auto',help='parts running at once: a number, or auto')
ap.add_argument('--prefix',default='g'); ap.add_argument('--only',nargs='*',help='render only these tags'); ap.add_argument('--plan',action='store_true',help='print the parts and stop')
ap.add_argument('--fps'); ap.add_argument('--dur'); ap.add_argument('--blur'); ap.add_argument('--shutter')
a=ap.parse_args()
if a.f1<=a.f0 or a.size<1: sys.exit('need first_frame < last_frame and --size of at least 1')
parts=[(f'{a.prefix}{k}',s,min(s+a.size,a.f1)) for k,s in enumerate(range(a.f0,a.f1,a.size))]
todo=[p for p in parts if not a.only or p[0] in a.only]
if a.only and len(todo)!=len(set(a.only)): sys.exit('unknown part in --only; the parts are '+' '.join(p[0] for p in parts))
jobs,why=auto_jobs() if a.jobs=='auto' else (max(1,int(a.jobs)),'--jobs')
jobs=min(jobs,len(todo)); print(f'{len(todo)} part{"s" if len(todo)!=1 else ""}, {jobs} at once ({why})',flush=True)
def listing():
    for tag,s,e in parts: print(f'{tag}  --f0 {s} --f1 {e}')
if a.plan: listing(); sys.exit(0)
extra=[x for k in ('fps','dur','blur','shutter') if getattr(a,k) is not None for x in ('--'+k,getattr(a,k))]
queue=list(todo); running=[]; failed=[]; t0=time.time()
try:
    while queue or running:
        while queue and len(running)<jobs and not failed:
            tag,s,e=queue.pop(0); running.append((tag,subprocess.Popen([sys.executable,os.path.join(HERE,'render.py'),str(s),str(e),tag]+extra)))
        if failed and not running: break
        time.sleep(.5)
        for item in running[:]:
            rc=item[1].poll()
            if rc is None: continue
            running.remove(item)
            if rc: failed.append(item[0])
except KeyboardInterrupt:
    for _,p in running: p.terminate()
    sys.exit('stopped')
if failed: sys.exit('render failed for '+' '.join(failed)+'; the other parts that finished are in work/')
print(f'rendered in {round(time.time()-t0)} s'); listing(); print('ALLDONE')
