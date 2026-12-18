"""Measure change INSIDE fixed scene regions in a locked-camera proof.
This measures pixel evolution, not narrative quality or a moving viewport.
"""
import json,math
from pathlib import Path

def inspect(movie,regions):
    import cv2,numpy as np
    if not isinstance(regions,list) or not 1<=len(regions)<=16:raise ValueError('Use 1–16 fixed content regions.')
    for r in regions:
        if set(r)-{'name','x','y','width','height'}:raise ValueError('Unknown region field.')
        values=[r.get(k) for k in ['x','y','width','height']]
        if any(not isinstance(v,(float,int)) or not math.isfinite(v) for v in values):raise ValueError('Regions use normalized coordinates.')
        x,y,w,h=values
        if min(x,y)<0 or min(w,h)<=0 or x+w>1 or y+h>1:raise ValueError('Region must fit inside the frame.')
    cap=cv2.VideoCapture(str(Path(movie).resolve(strict=True)));fps=cap.get(cv2.CAP_PROP_FPS)
    if not fps or not cap.isOpened():raise ValueError('Cannot decode video.')
    step=max(1,round(fps/6));samples=[{'first':None,'last':None,'count':0,'diffs':[]} for _ in regions];i=0
    while True:
        ok,frame=cap.read()
        if not ok:break
        if i%step==0:
            H,W=frame.shape[:2]
            for n,r in enumerate(regions):
                x,y,w,h=[r[k] for k in ['x','y','width','height']]
                crop=frame[round(y*H):round((y+h)*H),round(x*W):round((x+w)*W)]
                if not crop.size:raise ValueError('Region is too small.')
                current=cv2.resize(crop,(160,100),interpolation=cv2.INTER_AREA).astype('float32');state=samples[n]
                if state['last'] is not None:state['diffs'].append(float(np.mean(np.abs(current-state['last']))))
                else:state['first']=current
                state['last']=current;state['count']+=1
        i+=1
    cap.release();result=[]
    for r,state in zip(regions,samples):
        if state['count']<3:raise ValueError('Use a proof at least half a second long.')
        diffs=state['diffs']
        change=float(np.mean(np.abs(state['last']-state['first'])))
        active=sum(d>1.0 for d in diffs)/len(diffs)
        result.append({**r,'sample_count':state['count'],'mean_step_change':round(float(np.mean(diffs)),3),'first_last_change':round(change,3),'active_pair_share':round(active,3),'motion_observed':active>.25})
    return {'regions':result,'assumption':'Coordinates belong to fixed frames in a locked-camera proof. Moving the crop can produce a false positive. Inspect the actual story and state changes too.'}
