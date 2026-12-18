"""Original warm 28-second score and coffee-contact synthesis; no recordings."""
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
sr=48000;seconds=28;n=sr*seconds;out=np.zeros((n,2));rng=np.random.default_rng(771)
def add(at,sig,gain=1,pan=0):
 a=int(at*sr)
 if a>=n:return
 if a<0:sig=sig[-a:];a=0
 b=min(n,a+len(sig));sig=sig[:b-a]*gain
 out[a:b,0]+=sig*np.sqrt((1-pan)/2);out[a:b,1]+=sig*np.sqrt((1+pan)/2)
def hz(m):return 440*2**((m-69)/12)
beat=60/86
chords=[[45,52,57,60,64],[41,48,53,57,60],[48,55,60,64,67],[43,50,55,59,62]]
for bar in range(10):
 at=bar*beat*4;notes=chords[(bar//2)%4];x=np.arange(int(sr*4.3))/sr
 for j,m in enumerate(notes):
  env=(1-np.exp(-x*90))*np.exp(-x*1.1);wave=(np.sin(2*np.pi*hz(m)*x)+.3*np.sin(2*np.pi*hz(m)*2*x)*np.exp(-x*2))
  add(at+j*.014,wave*env,.065,(-.6+j*.3));add(at+.25+j*.014,wave*env,.015,.4-j*.2)
 for k in range(4):
  a=at+k*beat;x=np.arange(int(sr*.48))/sr
  if a>3 and a<23:
   add(a,np.sin(2*np.pi*(42*x+55*(1-np.exp(-x*28))/28))*np.exp(-x*14),.20)
   if k%2:add(a,(rng.normal(0,1,len(x)))*np.exp(-x*44),.021,.3)
  add(a,np.sin(2*np.pi*hz(notes[0]-12)*x)*np.exp(-x*8)*(1-np.exp(-x*80)),.13)
 for k in range(8):
  a=at+k*beat*.5;x=np.arange(int(sr*.55))/sr;m=notes[[0,2,4,3,2,1,3,4][k]]+12
  add(a,(np.sin(2*np.pi*hz(m)*x)+.12*np.sin(2*np.pi*hz(m)*5*x))*np.exp(-x*8)*(1-np.exp(-x*250)),.037,np.sin(k)*.5)
# Bean contacts lead the pattern, small and dry.
for i in range(36):
 a=.12+i*.185;x=np.arange(int(sr*.09))/sr
 add(a,(rng.normal(0,1,len(x))*.35+np.sin(2*np.pi*(800+i%6*130)*x))*np.exp(-x*80),.017,np.sin(i*1.7)*.6)
# Continuous pour with a soft stochastic liquid texture, 12.2–16.6 seconds.
x=np.arange(int(sr*4.4))/sr;noise=rng.normal(0,1,len(x));low=np.convolve(noise,np.ones(24)/24,mode='same');env=np.minimum(x/.2,1)*np.minimum((4.4-x)/.35,1)
add(12.2,(low+.045*np.sin(2*np.pi*(250*x+9*np.sin(x*7))))*env,.13,-.1)
for at in [12,18,22]:
 x=np.arange(int(sr*.7))/sr;env=np.sin(np.pi*x/.7)**2;air=rng.normal(0,1,len(x));air=np.convolve(air,np.ones(9)/9,mode='same');add(at-.24,air*env,.06,.35);add(at+.18,np.sin(2*np.pi*70*x)*np.exp(-x*18),.12)
# Gentle resolved ending.
x=np.arange(sr*4)/sr
for m in [45,52,57,60,64]:add(24,np.sin(2*np.pi*hz(m)*x)*np.exp(-x*1.0)*(1-np.exp(-x*70)),.045)
t=np.arange(n)/sr;out*=np.minimum(t/.08,1)[:,None]*np.clip((28-t)/1.4,0,1)[:,None];out=np.tanh(out)
write(Path(__file__).parent/'public/coffee-score.wav',sr,(out*32767).astype(np.int16))
