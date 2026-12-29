"""How many render.py parts this machine should run at once. Standard library only: macOS, Windows, Linux.
   python3 _machine.py        prints the number and what it was based on
   Running more parts at once finishes sooner but does the same total work and makes more heat, so the number is
   held back by what the machine has to spare:
     fast cores    one part keeps about two cores busy; past the fast cores extra parts stop paying off
     free memory   one part is about 2 GB (measured at 1080x1920: browser, Python and its two encoders)
     no fan        a MacBook Air cannot hold a long full load, so at most 2
     low power     1: the machine was asked to stay cool and quiet (macOS Low Power Mode, Windows battery saver)
   REEL_JOBS=N overrides everything."""
import os,re,subprocess,sys
CAP=6            # measured on a 10-core laptop: throughput stopped rising between 4 and 6 parts and fell at 8
SPARE_GB=1.0; PART_GB=2.0
def _out(cmd):
    try: return subprocess.run(cmd,capture_output=True,text=True,timeout=10).stdout
    except Exception: return ''
def fast_cores():
    """performance cores on Apple silicon; elsewhere half the logical processors (an estimate of the physical cores)"""
    if sys.platform=='darwin':
        for key in ('hw.perflevel0.physicalcpu','hw.physicalcpu'):
            v=_out(['sysctl','-n',key]).strip()
            if v.isdigit() and int(v)>0: return int(v)
    return max(1,(os.cpu_count() or 2)//2)
def free_gb():
    """memory that can be used without swapping, in GB, or None when it cannot be read"""
    try:
        if sys.platform=='darwin':
            vm=_out(['vm_stat']); page=int(re.search(r'page size of (\d+)',vm).group(1))
            return sum(int(re.search(k+r':\s+(\d+)',vm).group(1)) for k in ('Pages free','Pages inactive','Pages speculative'))*page/2**30
        if sys.platform=='win32':
            import ctypes
            class M(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in ('total','avail','tp','ap','tv','av','ex')]
            m=M(); m.n=ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail/2**30
        return int(re.search(r'MemAvailable:\s+(\d+)',open('/proc/meminfo').read()).group(1))/2**20
    except Exception: return None
def fanless():
    """a MacBook Air has no fan"""
    return sys.platform=='darwin' and 'MacBook Air' in _out(['system_profiler','SPHardwareDataType'])
def low_power():
    """macOS Low Power Mode or Windows battery saver"""
    try:
        if sys.platform=='darwin':
            m=re.search(r'^\s*(?:lowpowermode|powermode)\s+(\d)',_out(['pmset','-g']),re.M); return bool(m and m.group(1)=='1')
        if sys.platform=='win32':
            import ctypes
            class S(ctypes.Structure): _fields_=[('ac',ctypes.c_ubyte),('flag',ctypes.c_ubyte),('pct',ctypes.c_ubyte),('saver',ctypes.c_ubyte),('life',ctypes.c_ulong),('full',ctypes.c_ulong)]
            s=S(); ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(s)); return s.saver==1
    except Exception: pass
    return False
def auto_jobs():
    """(parts to run at once, reason) for this machine right now"""
    env=os.environ.get('REEL_JOBS','')
    if env.isdigit() and int(env)>0: return int(env),'REEL_JOBS'
    cores=fast_cores(); mem=free_gb(); air=fanless(); lp=low_power(); n=min(cores,CAP)
    if mem is not None: n=min(n,int((mem-SPARE_GB)/PART_GB))
    if air: n=min(n,2)
    if lp: n=1
    why=f"{cores} fast cores, "+(f"{mem:.1f} GB free" if mem is not None else 'free memory unknown')+(', no fan' if air else '')+(', low power mode' if lp else '')
    return max(1,n),why
if __name__=='__main__':
    n,why=auto_jobs(); print(f'{n} at once ({why})')
