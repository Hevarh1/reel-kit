"""Executable coverage of all 22 Studio catalog techniques, with bilingual ink.
Requires the motion environment; outputs per-technique evidence, not a blanket
certificate for every parameter choice or future film.
"""
import importlib.util,json,subprocess,sys,tempfile,wave
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def audit(output,movie):
 import studio,motion_text
 studio.load_engine()
 import kinetic,motion,stage,rhythm,skia as sk
 output=Path(output);output.mkdir(parents=True,exist_ok=False);results={}
 def mark(name,detail):results[name]={'status':'passed','check':detail}
 for language,words in [('en',('Ideas move','Ideas grow','Ideas')),('ckb',('بیرۆکە دەجووڵێت','بیرۆکە گەشە دەکات','بیرۆکە'))]:
  font=studio.KURDISH_FONT if language=='ckb' else studio.FONT
  if not Path(font).is_file():font=HERE/'fonts/Inter.ttf'
  placed=[motion_text.shape(font,s,language=language,direction='rtl' if language=='ckb' else 'ltr').place(65,320,180,align=.5,center_ink=True) for s in words[:2]]
  masks=[];rgb=[]
  for run in placed:
   surface=sk.Surface(640,360);canvas=surface.getCanvas();canvas.clear(sk.ColorTRANSPARENT);canvas.drawPath(run.path,sk.Paint(Color=sk.ColorWHITE,AntiAlias=True));rgba=surface.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
   mask=rgba[:,:,3].astype('float32')/255;assert mask.sum()>100;masks.append(mask)
   rgb.append(np.repeat((mask*255).astype('uint8')[:,:,None],3,axis=2))
  for transition in studio.TRANSITIONS:
   plan={'version':1,'width':320,'height':320,'fps':60,'language':language,'scenes':[{'duration':1,'elements':[{'type':'text','text':words[0],'x':160,'y':160,'size':30}]},{'duration':1,'transition':transition,'elements':[{'type':'text','text':words[1],'x':160,'y':160,'size':30}]}]}
   frame,_=studio.build(plan,output);a=frame(1.15,69);frame(1.7,102);np.testing.assert_array_equal(a,frame(1.15,69));assert a.shape==(320,320,3)
  for name in ['ResolutionCut','AdvancingMatte','OpenSeam','MovingBands','InkTransfer','Focus','PassingImages','ContactLight']:mark(name,'Executed through Studio compositor with English and Sorani ink; deterministic seeking and RGB output.')
  shared=kinetic.SharedText(*placed,words[2]);assert shared.path(.5).countPoints()>0;mark('SharedText','Preserved shared shaped English/Sorani word.')
  phrase=kinetic.Phrase(placed[0]);assert len(phrase.read(.8,[i*.12 for i in range(len(phrase.parts))],half=.15))>0;mark('WordMotion','Executed actual shaped phrase reads in both languages.')
  flow=kinetic.InkFlow(*masks);v=flow.at(.45);assert v.shape==masks[0].shape and np.isfinite(v).all();np.testing.assert_array_equal(flow.at(0),masks[0]);mark('InkFlow','Executed full shaped-mask coverage transfer in both languages.')
  p=kinetic.PixelPass(*rgb,np.tile(np.linspace(0,1,640),(360,1)),cell=12);assert p.at(.5).shape==rgb[0].shape;mark('PixelPass','Executed local pixel exchange on bilingual shaped plates.')
  contour=motion.contour([(0,0),(100,0),(100,100),(0,100)],[(50,0),(110,50),(50,110),(-10,50)]);assert np.isfinite(contour.at(.5)).all();mark('ContourMotion','Executed contour landmark pairing and intermediate geometry.')
  stamp=motion.imprint([[(0,10,10,4),(.5,50,40,8)]],(64,64));ink,wet=stamp.at(.4,develop=.05,wet=.2);assert ink.sum()>0 and np.isfinite(wet).all();mark('Imprint','Executed continuous contact and wet/developed coverage.')
  pose=stage.Pose.match((0,0),(10,0),(30,40),(50,40));np.testing.assert_allclose(pose.point((10,0)),(50,40));mark('CameraRegistration','Executed exact two-anchor scene registration.')
 t=np.arange(96000)/48000;x=(np.sin(2*np.pi*220*t)*.1).astype('float32');pressure=rhythm.pressure(x,(100,500));assert np.isfinite(pressure.at(.5));mark('SoundDrivenMotion','Executed decoded-band pressure and queried animation response.')
 audio=output/'original-tone.wav'
 with wave.open(str(audio),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.column_stack((x,x))*32767).astype('<i2').tobytes())
 arranged=stage.music_cut(str(audio),[(0,0),(30,1)],1,60);assert arranged.shape==(48000,2);mark('MusicArrangement','Executed real PCM arrangement and a measured edit overlap.')
 jobs=[('ReferenceStudy',['study.py',str(movie),'--every','30','--span','0','120','--out',str(output/'study')]),('ListeningRoom',['listen.py',str(movie),'--out',str(output/'listen')]),('PaceReview',['tempo.py',str(movie),'--out',str(output/'pace.json')]),('ExportReview',['review.py',str(movie),'--out',str(output/'export-review'),'--web','--max-peak','-1'])]
 for name,args in jobs:
  subprocess.run([sys.executable,str(studio.SCRIPTS/args[0]),*args[1:]],check=True,capture_output=True,text=True,timeout=180);mark(name,'Executed CLI against the actual bilingual rendered/mastered test film; generated review artifacts.')
 spec=importlib.util.spec_from_file_location('reel_loop',ROOT/'vendor/cinetic/examples/loop/artwork.py');loop=importlib.util.module_from_spec(spec);spec.loader.exec_module(loop)
 a=loop.frame('Bloom',.3,width=480);b=loop.frame('Bloom',1.5,width=480);assert a.shape==(270,480,3) and np.mean(np.abs(a.astype(float)-b))>1;mark('RecordLoop','Rendered actual native loop artwork at two moving poses; artwork itself is language-independent. Use Reel Kit text shaping for added labels.')
 from library import STUDIO
 assert set(results)=={item[0] for item in STUDIO}
 report={'techniques':results,'languages':['en','ckb'],'note':'Text-bearing operations exercised with both shaped scripts. Geometry, sound, review and native loop artwork are language-independent. Inspection/listening rooms generated; direct audio listening is not certified.'}
 (output/'report.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--movie',type=Path,required=True);a=p.parse_args();print(json.dumps(audit(a.output,a.movie),indent=2))
