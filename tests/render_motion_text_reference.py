"""Compare actual outline text against Chromium's independent bidi/shaping path.

Manual integration check: uses isolated headless Chrome, no network.
Writes visual evidence and measured silhouette agreement under a supplied folder.
"""
import argparse
import base64
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'workflows/motion'))
import studio
import motion_text

CASES=[
    ('English','Make your ideas move','ltr','en',studio.FONT),
    ('Sorani','سڵاو کوردستان','rtl','ckb',studio.KURDISH_FONT),
    ('Sorani letters','ئێ ڕ ڵ ۆ ێ ڤ ژ گ پ چ','rtl','ckb',studio.KURDISH_FONT),
    ('Mixed scripts','ئەمە Reel Kit 2026 ـە','rtl','ckb',studio.KURDISH_FONT),
    ('English-first RTL','Reel Kit بۆ کوردی و English','rtl','ckb',studio.KURDISH_FONT),
    ('Brackets and digits','ڤیدیۆی جوان (Reel Kit) ١٢٣','rtl','ckb',studio.KURDISH_FONT),
    ('Joining and ZWNJ','بب ب\u200cب دەستپێک','rtl','ckb',studio.KURDISH_FONT),
]


def main(folder):
    import cv2 as cv
    import numpy as np
    from playwright.sync_api import sync_playwright
    studio.load_engine()
    import skia as sk
    folder.mkdir(parents=True,exist_ok=True)
    rows=[];results=[];W,H=1440,210;size=86
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':W,'height':H})
        page.set_content('<html><body></body></html>')
        for label,text,direction,language,font in CASES:
            axes={'wght':450,**({'opsz':32} if font==studio.FONT else {})}
            shape=motion_text.shape(font,text,axes=axes,direction=direction,language=language)
            surface=sk.Surface(W,H);c=surface.getCanvas();c.clear(sk.ColorWHITE)
            c.drawPath(shape.place(size,W/2,H/2,align=.5,center_ink=True).path,sk.Paint(Color=sk.ColorBLACK,AntiAlias=True))
            native=surface.makeImageSnapshot().toarray(colorType=sk.kRGB_888x_ColorType)[:,:,:3].copy()
            raw=page.evaluate('''async ({font,text,direction,size,W,H})=>{
              const face=new FontFace('TestFace','url(data:font/ttf;base64,'+font+')',{weight:'100 900'});
              document.fonts.add(await face.load());
              const canvas=document.createElement('canvas');canvas.width=W;canvas.height=H;
              const ctx=canvas.getContext('2d');ctx.fillStyle='white';ctx.fillRect(0,0,W,H);
              ctx.font='450 '+size+'px TestFace';ctx.direction=direction;ctx.textAlign='center';
              const box=ctx.measureText(text);ctx.fillStyle='black';
              ctx.fillText(text,W/2,H/2+(box.actualBoundingBoxAscent-box.actualBoundingBoxDescent)/2);
              return canvas.toDataURL('image/png').split(',')[1];
            }''',{'font':base64.b64encode(font.read_bytes()).decode(),'text':text,'direction':direction,'size':size,'W':W,'H':H})
            reference=cv.cvtColor(cv.imdecode(np.frombuffer(base64.b64decode(raw),np.uint8),cv.IMREAD_COLOR),cv.COLOR_BGR2RGB)
            masks=[(np.min(im,axis=2)<128).astype(np.uint8) for im in (native,reference)]
            crops=[];widths=[]
            for mask in masks:
                x,y,w,h=cv.boundingRect(cv.findNonZero(mask));widths.append(w);crops.append(mask[y:y+h,x:x+w])
            a,b=crops
            b=cv.resize(b,(a.shape[1],a.shape[0]),interpolation=cv.INTER_NEAREST)
            dilated=cv.dilate(b,np.ones((3,3),np.uint8))
            agreement=float((a*dilated).sum()/max(1,a.sum()))
            results.append({'case':label,'text':text,'native_width':widths[0],'browser_width':widths[1],
                            'silhouette_agreement_1px':round(agreement,4),'width_ratio':round(widths[0]/widths[1],4)})
            row=np.concatenate((native,reference),axis=1)
            row=cv.copyMakeBorder(row,32,0,0,0,cv.BORDER_CONSTANT,value=(32,38,42))
            cv.putText(row,label+' — Reel Kit outlines',(20,23),cv.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv.LINE_AA)
            cv.putText(row,'Chromium reference',(W+20,23),cv.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv.LINE_AA)
            rows.append(row)
        browser.close()
    cv.imwrite(str(folder/'text-reference.png'),cv.cvtColor(np.concatenate(rows),cv.COLOR_RGB2BGR))
    (folder/'text-reference.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(results,indent=2,ensure_ascii=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('output',type=Path)
    main(parser.parse_args().output)
