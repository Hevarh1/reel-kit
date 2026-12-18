"""Original deterministic 84-second electronic score; no sampled recordings."""
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
sr=48000;duration=84;n=sr*duration;t=np.arange(n)/sr;out=np.zeros((n,2),np.float64);rng=np.random.default_rng(2943)
def add(start,sig,level=1,pan=0):
 a=max(0,int(start*sr))
 if a>=n:return
 b=min(n,a+len(sig));sig=sig[:b-a]*level
 if len(sig):out[a:b,0]+=sig*np.sqrt((1-pan)/2);out[a:b,1]+=sig*np.sqrt((1+pan)/2)
def note(m):return 440*2**((m-69)/12)
chords=[[50,57,62,65],[46,53,58,62],[53,60,65,69],[48,55,60,64]]
for bar in range(42):
 start=bar*2;chapter=int(start//6);chord=chords[(bar//3)%4];x=np.arange(sr*3)/sr
 for j,m in enumerate(chord):
  freq=note(m);wave=(np.sin(2*np.pi*freq*x)+.23*np.sin(2*np.pi*freq*2*x)+.16*np.sin(2*np.pi*freq*1.003*x))
  env=np.minimum(x/.35,1)*np.clip((3-x)/.8,0,1);add(start,wave*env,.024,(-.6+j*.4))
 for beat in range(4):
  at=start+beat*.5;x=np.arange(int(sr*.43))/sr;freq=note(chord[0]-12)
  add(at,np.sin(2*np.pi*freq*x)*np.exp(-x*9)*np.minimum(x/.008,1),.20)
  if chapter not in [0,10] or bar%3==2:
   add(at,np.sin(2*np.pi*(44*x+85*(1-np.exp(-x*32))/32))*np.exp(-x*15),.34)
  if beat%2 and chapter not in [0,6,10]:
   noise=rng.normal(0,1,len(x));high=noise-np.roll(noise,1);add(at,high*np.exp(-x*25),.042,.16)
 for k in range(8):
  at=start+k*.25;x=np.arange(int(sr*.2))/sr;m=chord[[0,2,1,3,2,1,3,2][k]]+12;freq=note(m)
  pulse=(np.sin(2*np.pi*freq*x)+.3*np.sin(2*np.pi*freq*3*x))*np.exp(-x*17)*np.minimum(x/.006,1)
  level=.055 if chapter not in [0,10,13] else .026;add(at,pulse,level,np.sin(k)*.55);add(at+.375,pulse,level*.22,-np.sin(k)*.55)
  if chapter not in [0,10]:
   noise=rng.normal(0,1,len(x));add(at+.125,(noise-np.roll(noise,1))*np.exp(-x*100),.014,(-1)**k*.5)
for i in range(1,14):
 at=i*6-32/60;x=np.arange(int(sr*.8))/sr;noise=rng.normal(0,1,len(x));env=np.sin(np.pi*x/.8)**2
 # tonal lift and filtered-air transfer with an intentional gap before landing
 add(at-.42,(noise-np.roll(noise,1))*env,.025,(-1)**i*.5)
 add(at+.28,np.sin(2*np.pi*(70*x+28*(1-np.exp(-x*12))/12))*np.exp(-x*9),.18)
# Resolved ending and long tail.
x=np.arange(sr*4)/sr
for m in [50,57,62,65,69]:add(80,np.sin(2*np.pi*note(m)*x)*np.exp(-x*1.1)*np.minimum(x/.03,1),.045)
out*=np.minimum(t/.12,1)[:,None]*np.clip((84-t)/2.0,0,1)[:,None];out=np.tanh(out*1.2)
write(Path(__file__).parent/'public/foundry-score.wav',sr,(np.clip(out,-1,1)*32767).astype(np.int16))
