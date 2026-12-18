"""Original transition sounds, with Cinetic's measured stereo mastering."""
from pathlib import Path
import sys, wave, argparse
import numpy as np
from scipy.signal import butter,sosfiltfilt
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'workflows/motion'))
import studio
studio.load_engine()
import stage
RATE=48000

def save(name,x):
 p=HERE/'audio'/name
 x=x/max(1e-9,np.max(np.abs(x)))
 with wave.open(str(p),'wb') as w:
  w.setnchannels(2);w.setsampwidth(2);w.setframerate(RATE)
  w.writeframes((np.column_stack((x,x))*32700).astype('<i2').tobytes())
 return str(p),float(np.argmax(np.abs(x)))/RATE*1000,len(x)/RATE

def main():
 p=argparse.ArgumentParser();p.add_argument('--picture',default='picture.mp4');p.add_argument('--out',default='reel-kit-cinematic-master.mp4');p.add_argument('--cues',default='sound-cues.json');a=p.parse_args()
 rng=np.random.default_rng(180)
 t=np.arange(int(.8*RATE))/RATE
 n=sosfiltfilt(butter(2,[180,4500],btype='bandpass',fs=RATE,output='sos'),rng.normal(size=len(t)))
 x=n*np.sin(np.pi*t/.8)**3*.4+np.sin(2*np.pi*(70*t+40*t*t))*np.sin(np.pi*t/.8)**4*.35
 air,ha,la=save('portal-air.wav',x)
 t=np.arange(int(.42*RATE))/RATE
 x=np.sin(2*np.pi*(48*t+3*(1-np.exp(-t*18))))*np.exp(-t*13)*np.minimum(1,t/.008)
 thud,hb,lb=save('soft-contact.wav',x)
 t=np.arange(int(1.2*RATE))/RATE
 x=(np.sin(2*np.pi*760*t)+.3*np.sin(2*np.pi*1140*t))*np.exp(-t*5)*np.minimum(1,t/.012)
 glass,hc,lc=save('glass-tone.wav',x)
 cues=[stage.Cue(air,258,ha,0,la,-23,action='Dive through the illuminated face'),stage.Cue(thud,276,hb,0,lb,-24,action='Camera lands inside the corridor'),stage.Cue(air,536,ha,0,la,-22,action='Whip carries the frame left').follow([(516,950),(554,150)],1080,reach=.55),stage.Cue(thud,556,hb,0,lb,-25,action='Depth-field arrival'),stage.Cue(air,849,ha,0,la,-25,action='Central film expands to become the final scene'),stage.Cue(glass,1000,hc,0,lc,-32,action='Reel Kit title resolves')]
 stage.finish(HERE/'out'/a.picture,HERE/'out'/a.out,22,60,(str(HERE/'audio/machina.mp3'),48),cues=cues,ducks=[(276,.1,.35,1.3),(556,.1,.3,1.3)],fade=1.2,lufs=-14.5,log=HERE/'out'/a.cues)
 print(HERE/'out'/a.out)
if __name__=='__main__':main()
