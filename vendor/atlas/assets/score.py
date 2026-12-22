import numpy as np,wave
from scipy.signal import butter,sosfilt
fs=48000
pi=np.pi
r=np.random.default_rng(22341)
s=np.sin;cos=np.cos
def tt(d):return np.arange(round(fs*d))/fs
def sat(x):return np.clip(x,0,1)
def env(x,a=.006,h=.065):return sat(x/a)*sat((x[-1]-x)/h)
def nz(x,low,high):
 y=sosfilt(butter(2,[low,high],fs=fs,btype='band',output='sos'),r.normal(size=len(x)))
 return y/(y.std()+1e-9)
def hz(no):return 440*2**((no-69)/12)
y=np.zeros((int(fs*12.5),2))
def put(t,u,p=0,delay=0):
 i=int(round(t*fs));a=max(i,0);b=min(len(y),i+len(u))
 if b<=a:return
 y[a:b]+=u[a-i:b-i,None]*np.sqrt([1-p,1+p])
 if delay:
  for j in range(1,5):put(t+j*.18,u*delay**j,.64*(-1)**j)
def hit(t,g=1):
 x=tt(.48)
 phase=2*pi*(48*x+2.38*(1-np.exp(-x*66))+.4*(1-np.exp(-x*331)))
 u=np.tanh(1.28*s(phase))*np.exp(-9*x)
 u+=nz(x,1400,7500)*.12*np.exp(-220*x)
 put(t,g*.65*u*env(x,.00045,.09))
def snap(t,g):
 x=tt(.218)
 for j in range(3):
  put(t+.009*j,g*nz(x,780+j*280,6900)*np.exp(-x*(54 if j<2 else 23))*env(x,.0006,.09)*.071,(j-1)*.65)
 put(t,g*.114*s(2*pi*(193*x+.58*(1-np.exp(-x*66))))*np.exp(-23*x)*env(x,.001))
def hat(t,g,p):
 x=tt(.09)
 put(t,g*.035*nz(x,6000,14000)*np.exp(-52*x)*env(x,.001,.015),p)
def bell(t,no,g=1,p=0,dk=4,echo=.32):
 x=tt(1.8)
 phase=2*pi*hz(no)*x
 u=s(phase+.42*np.exp(-15*x)*s(phase*2.005))+.086*s(phase*2.002)+.059*s(phase*3.996)*np.exp(-x*4)
 put(t,g*.157*u*np.exp(-dk*x)*env(x,.002,.21),p,echo)
def pad(t,notes,g,d):
 x=tt(d)
 for j,n in enumerate(notes):
  for lr in (-1,1):
   f=hz(n+lr*.052+r.uniform(-.015,.015))
   ph=2*pi*f*x+.11*s(x*14+j)+r.random()*3
   u=s(ph)+.31*s(2*ph)+.22*s(3*ph)+.055*s(5*ph)
   side=1-.55*np.exp(-((x+t)%0.5)*11)
   put(t,.045*g*env(x,.21,.52)*u*side,lr*.76)
def bass(t,n,d,g):
 x=tt(d);ph=2*pi*(hz(n)*x+.15*(1-np.exp(-48*x)))
 u=s(ph+.22*s(ph))+.22*s(ph*2)+.10*s(ph*3)
 put(t,.236*g*env(x,.024,.077)*u)
def swish(t,d,g,base=350):
 x=tt(d);u=x/d
 for lr in (-1,1):
  flutter=1+.19*s(27*x+.9*lr)
  z=nz(x,base,base*3)*.75+nz(x,base*3,base*7)*.25
  put(t-.72*d+.021*lr,z*g*.15*flutter*np.exp(-abs(u-.72)*8.2)*env(x,.09,.19),.7*lr)
def tap(t,g,no=1100,p=.04):
 x=tt(.075)
 put(t,g*(.15*nz(x,2100,11500)*np.exp(-x*280)+.27*s(2*pi*no*x)*np.exp(-x*134)+.14*s(2*pi*no*.418*x)*np.exp(-x*70))*env(x,.00037,.012),p)


def key(t,n,g,d=.45,p=.1):
 x=tt(d);a=x*2*pi*hz(n)
 u=s(a+1.15*np.exp(-x*14)*s(a*2.001))+.18*s(a*2.01)+.115*s(a*3.008)
 u=u*np.exp(-x*4.88)*env(x,.0015,.083)
 put(t,g*u*.093,p,.16)
def pluck(t,n,d,g):
 x=tt(d);a=2*pi*(x*hz(n)+.32*(1-np.exp(-65*x)))
 u=s(a+.62*s(2*a)*np.exp(-21*x))+.283*s(2*a)+.116*s(a*3)+.19*s(4*a)*np.exp(-5*x)
 put(t,g*np.tanh(u*1.24)*.311*env(x,.009,.057))
def blip(t,g,n,p):
 x=tt(.126)
 ph=2*pi*hz(n)*(x+.018*(1-np.exp(-68*x)))
 put(t,.184*g*(s(ph)+.22*s(2*ph))*env(x,.002,.047)*np.exp(-x*19),p,.18)
def click(t,g):
 x=tt(.14)
 put(t,g*nz(x,250,2180)*.155*np.exp(-x*122)*env(x,.001))
 tap(t+.003,g*.77,1130);tap(t+.032,g*.62,722)
def flick(t,g):
 swish(t,.398,g,717)
 for j in range(6):tap(t-.078+.021*j,g*.246,1350+j*186,.6*s(j*.82))
def chords(t,notes,g,d):
 for j,n in enumerate(notes):key(t+.007*j,n,g,d,.54*cos(j*2.5))
def disco(t,n):
 for j,(a,step,d) in enumerate([(0,0,.304),(.364,12,.144),(.735,7,.2),(.952,0,.25),(1.316,10,.222),(1.682,12,.161)]):
  pluck(t+a,n+step,d,.99 if j in [0,3] else .63)
for j,a in enumerate([0,1.92,4.8,6.72,9.12]):
 root,notes=[(34,[53,57,60,65]),(31,[50,53,58,62]),(36,[51,55,58,62]),(29,[51,55,57,62]),(34,[53,57,60,65])][j]
 disco(a,root)
 chords(a,notes,.88,.67);chords(a+.733,notes,.64,.25);chords(a+1.344,notes,.62,.44)
 pad(a-.12,notes,.52,2.06)
for t in [0,.733,.96,1.68,1.92,2.88,3.606,4.8,5.534,5.76,6.72,7.44,7.68,8.16,9.12,9.84,10.08,10.803,11.04]:hit(t,.84 if t%.48<.02 or t%.48>.45 else .52)
for t in [.48,1.44,2.4,3.36,5.28,6.24,7.2,8.16,9.6,10.56]:snap(t,1.06)
for i in range(93):
 t=i*.12
 if 3.79<t<4.8 or 8.34<t<9.12:continue
 hat(t+.014*(i%2),1.11 if i%4==2 else (.55 if i%4==0 else .3),.38*cos(3*t))
 if i%13==3:hat(t+.064,.38,-.47)
for t,n in [(0,77),(.244,81),(.602,84),(.96,86),(1.32,81),(1.56,77),(1.69,74),(1.92,70),(2.28,74),(2.53,77),(2.88,81),(3.24,79),(3.73,74),(5.525,75),(5.762,79),(6.124,82),(6.36,86),(6.72,81),(7.08,77),(7.328,74),(7.688,72),(8.047,69),(8.165,72),(9.122,77),(9.364,81),(9.73,84),(10.08,86),(10.44,89),(10.682,84)]:
 key(t,n,1.24,.51,.29*s(t*7))
 bell(t,n-12,.55,-.24,5.46,.21)
swish(.431,.86,.82,232);flick(.666,.87)
for t in [.915,1.106,9.639,9.808]:swish(t,.28,.52,1610)
flick(2.319,.9);swish(2.545,.78,.64,262)
blip(2.747,.68,74,-.22);swish(3.059,.52,.42,433)
click(3.407,1.02);blip(3.453,.75,79,.4);blip(3.512,.72,84,.28)
swish(3.851,.523,.66,400)
click(4.348,1.32);swish(4.626,.71,.96,259)
for j,n in enumerate([74,81,86]):bell(4.795+j*.097,n,.98,.18*j,3.95,.18)
swish(6.125,1.37,.97,222)
for j in range(81):
 q=j/80
 t=5.843+q*2.54
 tap(t,.145+.06*s(q*9),710+1234*q,.74*s(j*.84))
 if j%7==0:blip(t,.25,[65,69,72,74,77,81,84,86,89,93,96,98][j//7],.6*cos(j))
click(8.405,.88);bell(8.425,82,.8);bell(8.538,89,.66)
swish(9.072,.75,1.02,237);flick(9.327,.68)
for i in range(42):tap(9.115+r.uniform(0,.603),r.uniform(.05,.22),r.uniform(987,4251),r.uniform(-1,1))
swish(10.847,.86,.88,304)
for j,n in enumerate([70,77,81,84,86]):
 bell(11.035+j*.094,n,.79,.13*cos(j),3.35,.19)
pluck(11.054,34,.855,.81);chords(11.04,[53,57,60,65,69],.76,.95)
x=tt(12.5);y*=env(x,.003,.46)[:,None]
with wave.open('mix.wav','wb') as f:
 f.setparams((2,2,fs,0,'NONE',''))
 f.writeframes((30200*np.tanh(1.35*y)).astype('<i2').tobytes())

