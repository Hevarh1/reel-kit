"""Decoded film review and interior evidence. Run after the final master exists."""
import json,sys,subprocess
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parents[2];project=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'workflows/motion'));from content_motion import inspect
master=Path(sys.argv[1]).resolve();out=project/'master-review';out.mkdir(exist_ok=True)
cap=cv2.VideoCapture(str(master));assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT))==5040
canvas=np.full((4*505,1080,3),25,'uint8');frames=[60,240,500,860,1220,1580,1940,2300,2660,3020,3380,3740,4100,4460,4820,4960]
for j,f in enumerate(frames):
 cap.set(cv2.CAP_PROP_POS_FRAMES,f);ok,im=cap.read();assert ok
 x=j%4*270;y=j//4*505;canvas[y:y+480,x:x+270]=cv2.resize(im,(270,480));cv2.putText(canvas,f'{f/60:.2f}s',(x+8,y+499),cv2.FONT_HERSHEY_SIMPLEX,.4,(255,255,255),1)
cv2.imwrite(str(out/'chapters.jpg'),canvas)
# Decode dense samples spanning every join; titles may crop during the intentional travel.
for page in range(3):
 ids=list(range(1+page*5,min(14,6+page*5)));sheet=np.full((len(ids)*320,1080,3),25,'uint8')
 for row,i in enumerate(ids):
  for col,delta in enumerate([0,12,25,40,58,85]):
   f=i*360-32+delta;cap.set(cv2.CAP_PROP_POS_FRAMES,f);ok,im=cap.read();assert ok
   sheet[row*320:row*320+320,col*180:(col+1)*180]=cv2.resize(im,(180,320))
 cv2.imwrite(str(out/f'joins-{page}.jpg'),sheet)
cap.release()
measurements=[]
for name,start,end in [('assembly',13,17),('material',19,23),('interaction',25,29),('ink-pixels',49,53),('sound',67,71)]:
 clip=out/(name+'.mp4')
 subprocess.run(['ffmpeg','-v','error','-n','-ss',str(start),'-i',str(master),'-t',str(end-start),'-an','-vf','scale=540:960','-c:v','libx264','-crf','20',str(clip)],check=True)
 result=inspect(clip,[{'name':name,'x':.14,'y':.35,'width':.72,'height':.38}]);measurements.append({'start':start,'end':end,**result})
(out/'content-motion.json').write_text(json.dumps(measurements,indent=2)+'\n')
print(json.dumps([{'scene':m['regions'][0]['name'],'active_pair_share':m['regions'][0]['active_pair_share']} for m in measurements]))
