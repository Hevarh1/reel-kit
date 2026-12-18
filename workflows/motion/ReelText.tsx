/** Whole-run typography for English, Kurdish Sorani, Arabic and mixed text.
 * Keep the browser's shaping/bidi intact. Do not split joined-script characters.
 */
import React, {useEffect, useState} from 'react';
import {cancelRender, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';

let ready: Promise<void> | undefined;
export const loadReelFonts = () => {
  if (!ready) ready = Promise.all([
    ['ReelVazirmatn','Vazirmatn.ttf'], ['ReelInter','Inter.ttf'],
  ].map(async ([name,file]) => {
    const face=new FontFace(name,`url("${staticFile('reel-kit/fonts/'+file)}")`,{weight:'100 900'});
    document.fonts.add(await face.load());
  })).then(()=>undefined);
  return ready;
};

export const ReelText: React.FC<{
  text:string; language?:string; direction?:'auto'|'rtl'|'ltr';
  at?:number; duration?:number; size?:number; weight?:number; color?:string;
  motion?:'rise'|'focus'|'reveal'|'scale'|'none'; style?:React.CSSProperties;
}> = ({text,language='auto',direction='auto',at=0,duration=22,size=88,weight=450,
       color='#101416',motion='focus',style}) => {
  const frame=useCurrentFrame();
  const [handle]=useState(()=>delayRender('Load Reel Kit bilingual fonts'));
  useEffect(()=>{loadReelFonts().then(()=>continueRender(handle)).catch(error=>cancelRender(error));},[handle]);
  const joined=/[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]/u.test(text);
  const rtl=direction==='rtl'||direction==='auto'&&(language==='ckb'||language==='ar'||language==='fa'||/^[^A-Za-z\u0600-\u06ff]*[\u0600-\u06ff]/u.test(text));
  const q=Math.max(0,Math.min(1,(frame-at)/Math.max(1,duration)));
  const p=1-Math.pow(1-q,4);
  if(frame<at)return null;
  return <div lang={language==='auto'?(joined?'ckb':'en'):language} dir={direction==='auto'?(rtl?'rtl':'ltr'):direction}
    style={{fontFamily:joined?'ReelVazirmatn, sans-serif':'ReelInter, sans-serif',fontSize:size,
      fontWeight:weight,lineHeight:1.5,textAlign:'center',whiteSpace:'pre-wrap',unicodeBidi:'isolate',
      letterSpacing:0,color,opacity:motion==='none'?1:Math.min(1,q*5),
      transform:motion==='rise'?`translateY(${(1-p)*28}px)`:motion==='scale'?`scale(${.94+.06*p})`:undefined,
      filter:motion==='focus'?`blur(${(1-p)*7}px)`:undefined,
      clipPath:motion==='reveal'?`inset(0 ${rtl?0:(1-p)*100}% 0 ${rtl?(1-p)*100:0}%)`:undefined,...style}}>{text}</div>;
};
