"""Decoded coffee film evidence, including the fixed-camera bean/cup morph."""
from pathlib import Path
import cv2,numpy as np,json,sys,subprocess
p=Path(__file__).resolve().parent;root=p.parents[1];sys.path.insert(0,str(root/'workflows/motion'));from content_motion import inspect
movie=Path(sys.argv[1]).resolve();out=p/('master-review-'+movie.stem);out.mkdir(exist_ok=True)
cap=cv2.VideoCapture(str(movie));assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT))==1680
frames=[45,150,300,430,530,620,695,850,1000,1160,1450,1580];sheet=np.zeros((3*480,4*270,3),'uint8')
for j,f in enumerate(frames):
 cap.set(cv2.CAP_PROP_POS_FRAMES,f);ok,im=cap.read();assert ok;sheet[j//4*480:j//4*480+480,j%4*270:j%4*270+270]=cv2.resize(im,(270,480))
cv2.imwrite(str(out/'chapters.jpg'),sheet)
for row,start in enumerate([720,1080,1320]):
 strip=np.zeros((480,6*270,3),'uint8')
 for col,delta in enumerate([-5,5,16,28,40,65]):
  cap.set(cv2.CAP_PROP_POS_FRAMES,start+delta);ok,im=cap.read();assert ok;strip[:,col*270:col*270+270]=cv2.resize(im,(270,480))
 cv2.imwrite(str(out/f'join-{start}.jpg'),strip)
cap.release()
clip=out/'locked-morph.mp4';subprocess.run(['ffmpeg','-v','error','-n','-ss','7','-i',str(movie),'-t','4','-an','-vf','scale=540:960','-c:v','libx264','-crf','20',str(clip)],check=True)
r=inspect(clip,[{'name':'beans forming the actual cup','x':.14,'y':.34,'width':.76,'height':.40}]);(out/'internal-motion.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
