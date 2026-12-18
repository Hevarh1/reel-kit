"""Original contact effects and Cinetic's measured soundtrack mastering."""
from pathlib import Path
import argparse
import json
import sys
import wave

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'workflows/motion'))
import studio
studio.load_engine()
import numpy as np
from scipy.signal import butter,sosfiltfilt
import stage

RATE=48000;SECONDS=20;FPS=60

def save(name,samples):
    source=HERE/'audio'/name
    data=np.column_stack([samples,samples])
    with wave.open(str(source),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(RATE)
        f.writeframes((np.clip(data,-1,1)*32767).astype('<i2').tobytes())
    hit=float(np.argmax(np.abs(samples)))/RATE*1000
    return source,hit,len(samples)/RATE

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--picture',default='picture.mp4');parser.add_argument('--out',default='reel-kit-kurdish.mp4');parser.add_argument('--cues',default='sound-cues.json');args=parser.parse_args()
    rng=np.random.default_rng(78)
    t=np.arange(round(.6*RATE))/RATE
    noise=sosfiltfilt(butter(2,[500,5800],btype='bandpass',fs=RATE,output='sos'),rng.normal(0,1,len(t)))
    brush=noise*np.sin(np.pi*np.minimum(1,t/.6))**2*np.exp(-t*2)
    brush/=np.max(np.abs(brush));a,ha,la=save('brush.wav',brush)
    t=np.arange(round(.32*RATE))/RATE
    ink=(np.sin(2*np.pi*(95*t+13*(1-np.exp(-t*24))))*np.exp(-t*24)
         +rng.normal(0,.15,len(t))*np.exp(-t*55))
    ink*=np.minimum(1,t/.003);ink/=np.max(np.abs(ink));b,hb,lb=save('ink.wav',ink)
    t=np.arange(round(.09*RATE))/RATE
    tick=np.sin(2*np.pi*1450*t)*np.exp(-t*80)*np.minimum(1,t/.002)
    tick/=np.max(np.abs(tick));d,hd,ld=save('tick.wav',tick)
    cues=[
        stage.Cue(str(a),30,ha,0,la,-28,action='The shaped word acquires ink'),
        stage.Cue(str(a),207,ha,0,la,-25,action='Ink transfer in flight').follow([(192,800),(240,300)],1080,reach=.4),
        stage.Cue(str(b),240,hb,0,lb,-23,action='The word for motion lands'),
        stage.Cue(str(a),394,ha,0,la,-28,action='Seam opens onto the video'),
        stage.Cue(str(a),587,ha,0,la,-29,action='Video canvas fills the frame'),
        stage.Cue(str(d),790,hd,0,ld,-31,action='First style arrives',pan=-.35),
        stage.Cue(str(d),796,hd,0,ld,-31,action='Second style arrives'),
        stage.Cue(str(d),802,hd,0,ld,-31,action='Third style arrives',pan=.35),
    ]
    # Native Cinetic audition utility: preserve aligned candidate snippets and their measurements.
    audition=HERE/'audio/audition.wav'
    if not audition.exists():
        result=stage.audition([(str(HERE/'audio/origami.mp3'),15.184766),
                              (str(HERE/'audio/electric-dreams.mp3'),15.243)],audition,seconds=7)
        (HERE/'audio/audition.json').write_text(json.dumps(result,indent=2)+'\n')
    stage.finish(HERE/'exports'/args.picture,HERE/'exports'/args.out,SECONDS,FPS,
                 (str(HERE/'audio/origami.mp3'),15.184766),cues=cues,
                 ducks=[(240,.08,.26,1.5)],fade=1.0,lufs=-14.5,log=HERE/'exports'/args.cues)
    print(HERE/'exports'/args.out)

if __name__=='__main__':main()
