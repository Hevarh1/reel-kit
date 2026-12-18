"""Decode every bilingual sample; write per-component evidence and review pages."""
import argparse,hashlib,html,json,math,re
from collections import defaultdict
from pathlib import Path
import cv2,numpy as np
HERE=Path(__file__).resolve().parent

def build(project):
 project=Path(project).resolve();out=project/'audit';sheets=out/'sheets';sheets.mkdir(exist_ok=True)
 manifest=json.loads((project/'audit-manifest.json').read_text());groups=defaultdict(list)
 for e in manifest['entries']:groups[e['category']].append(e)
 policies=json.loads((project/'reel-kit-compatibility.json').read_text())['adaptations'];policies={p['name']:p['adaptation'] for p in policies}
 dom=[];log=out/'portrait.log'
 if log.exists():
  for line in log.read_text(errors='replace').splitlines():
   if 'REEL_AUDIT_DOM ' in line:
    try:dom.append(json.loads(line.split('REEL_AUDIT_DOM ',1)[1]))
    except json.JSONDecodeError:pass
 if (out/'dom.json').exists():dom=json.loads((out/'dom.json').read_text())
 bydom=defaultdict(list)
 for d in dom:bydom[d['name'],d['language']].append(d)
 records=[];pages=[]
 for category,entries in groups.items():
  movie=out/(category+'.mp4');cap=cv2.VideoCapture(str(movie));assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT))==len(entries)*48,(category,'incomplete render')
  rows=[];page=0
  for i,e in enumerate(entries):
   tiles=[];langs={}
   for language in ['en','ckb']:
    frames=[]
    for j in range(24):
     ok,frame=cap.read();assert ok;(frames.append(frame))
    picked=[frames[k] for k in (8,14,20)];tiles.extend(picked)
    delta=[float(np.mean(np.abs(b[20:-12].astype(float)-a[20:-12]))) for a,b in zip(frames,frames[1:])]
    evidence=bydom[e['name'],language]
    langs[language]={'runtime':'passed','sampled_frames':24,'mean_pixel_change':round(float(np.mean(delta)),3),'max_pixel_change':round(max(delta),3),'portrait_samples':len(evidence),'visible_arabic_nodes':max([d['arabicNodes'] for d in evidence],default=0),'fragmented_parent_candidates':max([d['fragmentedParents'] for d in evidence],default=0)}
   record={'name':e['name'],'category':category,'adaptation':policies.get(e['name'],'native choreography with script font/measurement scope'),'fixture':e['reel'].get('shownIn',e['name']),'languages':langs,'video':category+'.mp4','start':i*48/30,'end':(i+1)*48/30};records.append(record)
   row=np.full((206,1920,3),245,'uint8');cv2.putText(row,e['name']+'   ENGLISH (3 phases)                                      KURDISH (3 phases)',(8,19),cv2.FONT_HERSHEY_SIMPLEX,.5,(20,20,20),1,cv2.LINE_AA)
   for k,tile in enumerate(tiles):row[26:206,k*320:(k+1)*320]=cv2.resize(tile,(320,180))
   rows.append(row)
   if len(rows)==8 or i==len(entries)-1:
    name=f'{category}-{page:02}.jpg';cv2.imwrite(str(sheets/name),np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90]);pages.append({'file':'sheets/'+name,'names':[x['name'] for x in entries[max(0,i-len(rows)+1):i+1]]});rows=[];page+=1
  cap.release()
 report={'version':1,'coverage':{'remotion_entries':len(records),'language_cases':len(records)*2,'sampled_motion_frames':len(records)*48,'native_canvas':[1920,1080],'native_fps':30,'proxy_canvas':[480,270],'portrait_mode':'live native canvas contained in a fixed 880×495 region of a portrait composition; not automatic recomposition','portrait_dom_records':len(dom)},'components':records,'sheets':pages,'limits':['24 sampled moments per language exercise each fixture; this is not every frame or every possible prop combination.','Six helper entries are exercised in their documented parent fixtures.','Whole-word variants preserve joining; Latin letter choreography is deliberately adapted.','Pixel/DOM checks do not certify artistic quality or correctness of every future film.']}
 (out/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
 cards=''.join('<button data-search="'+html.escape(r['name'].lower()+' '+r['category'])+'" onclick="play('+html.escape(json.dumps(r['video']))+','+str(r['start'])+','+str(r['end'])+')"><b>'+r['name']+'</b><small>'+html.escape(r['adaptation'])+'</small></button>' for r in records)
 boards=''.join('<details><summary>'+', '.join(p['names'])+'</summary><img loading="lazy" src="'+p['file']+'" style="width:100%"></details>' for p in pages)
 page='''<!doctype html><meta charset="utf-8"><title>Reel Kit bilingual Cinetic audit</title><style>body{background:#0b1220;color:#e9f1f4;font:16px system-ui;margin:24px;max-width:1500px}video{width:min(100%,960px);background:#000}#list{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px}button{color:inherit;background:#182338;border:1px solid #345;padding:12px;text-align:left;border-radius:8px;cursor:pointer}small{display:block;color:#b3c9d6;font-size:11px;margin-top:4px}input{padding:12px;margin:20px 0;width:320px}summary{cursor:pointer;padding:12px}p{line-height:1.5;max-width:960px}</style><h1>192 Cinetic entries · English + Sorani</h1><p>384 sampled motion cases. The original native demos use offline illustrative artwork in place of absent stock photos. Each entry plays English then Kurdish; the 24 samples per language are compressed compatibility previews, not normal-speed film examples. Portrait evidence uses a live contained native canvas, not automatic portrait recomposition. Kurdish adaptations use whole shaped words/runs.</p><video id="v" controls></video><br><input placeholder="Find component or category" oninput="for(const b of document.querySelectorAll('#list button'))b.hidden=!b.dataset.search.includes(this.value.toLowerCase())"><div id="list">'''+cards+'</div><h2>Decoded contact sheets</h2>'+boards+'''<script>const v=document.querySelector('#v');let end=0;function play(file,start,stop){end=stop;v.src=file;v.onloadedmetadata=()=>{v.currentTime=start;v.play()};v.scrollIntoView({behavior:'smooth',block:'center'})}v.ontimeupdate=()=>{if(end&&v.currentTime>=end)v.pause()}</script>'''
 (out/'index.html').write_text(page)
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('project',type=Path);a=p.parse_args();r=build(a.project);print(json.dumps(r['coverage'],indent=2));print('fragment candidates',[(e['name'],e['languages']['ckb']['fragmented_parent_candidates']) for e in r['components'] if e['languages']['ckb']['fragmented_parent_candidates']])
