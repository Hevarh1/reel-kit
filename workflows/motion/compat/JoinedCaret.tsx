/** RTL caret travel measured from the actual shaped prefix, not LTR glyph ends. */
import React from 'react';
import {AbsoluteFill,useCurrentFrame,useVideoConfig} from 'remotion';
import {useTextWidth} from '../../kit/type';
export const JoinedCaret:React.FC<{kind:string;p:any}>=({kind,p})=>{
 const f=useCurrentFrame(),{width:W,height:H,fps}=useVideoConfig(),start=p.at??0;
 const letters=Array.from(String(p.text)),cam=kind==='CaretCam';
 const typeAt=cam?start:start+(p.blinks??2)*16;
 const per=cam?(p.rate??2):fps/(p.cps??11);
 const shown=Math.max(0,Math.min(letters.length,Math.floor((f-typeAt)/per)));
 const typed=letters.slice(0,shown).join('');
 const inAt=p.inAt??start+20,outAt=Math.max(inAt+12,p.outAt??typeAt+letters.length*per-4);
 const macro=cam&&f>=inAt&&f<outAt;
 const size=cam?(macro?(p.size??Math.min(W,H)*.3):(p.wideSize??Math.min(W,H)*.025)):(p.size??Math.min(H*.52,W*.29));
 const color=cam?(p.ink??'#111820'):(p.color??'#e4e4e2');
 const style:React.CSSProperties={fontFamily:'ReelVazirmatn',fontSize:size,fontWeight:p.weight??450,lineHeight:1.35,letterSpacing:0,direction:'rtl',whiteSpace:'pre'};
 const tw=useTextWidth(typed||' ',style),full=tw<=W*(p.fill??.95);
 const edge=cam?(p.anchor??.4):1-(p.edge??.6),caretX=full&&!macro?W/2-tw/2:W*edge;
 const blink=f<typeAt?(f-start)%16<10:shown<letters.length||Math.floor((f-typeAt)/15)%2===0;
 if(f<start||(p.leaveAt!==undefined&&f>=p.leaveAt))return null;
 const cursor=<span style={{display:'inline-block',width:Math.max(2,size*.04),height:size*.95,background:p.caretColor??color,opacity:blink?1:0,flexShrink:0}}/>;
 if(cam&&!macro){const w=p.w??W*.48,h=size*2.8;return <AbsoluteFill>{p.children}<div dir="rtl" style={{position:'absolute',left:(p.x??W/2)-w/2,top:(p.y??H/2)-h/2,width:w,height:h,borderRadius:h/2,background:p.color??'#e9f0f0dd',display:'flex',alignItems:'center',padding:'0 '+size+'px',boxSizing:'border-box',overflow:'hidden',gap:4,...style,color}}><span>{typed}</span>{cursor}</div></AbsoluteFill>;}
 return <AbsoluteFill style={{overflow:'hidden'}}>
  {cam&&<>{p.children}<div style={{position:'absolute',left:0,right:0,top:H/2-size*.9,height:size*1.8,background:p.color??'#e4ececdd'}}/></>}
  <div dir="rtl" style={{position:'absolute',left:caretX,top:(p.y??H/2)-size*.675,width:Math.max(1,tw),height:size*1.35,...style,color,textAlign:'right'}}>{typed}</div>
  <div style={{position:'absolute',left:caretX-size*.07,top:(p.y??H/2)-size*.48}}>{cursor}</div>
 </AbsoluteFill>;
};
