/** Joined-script variants for LTR word-span and within-word split algorithms.
 * Keep complete word shapes, RTL reading order, live picture/node slots and exits.
 */
import React from 'react';
import {Img,staticFile,useCurrentFrame,useVideoConfig} from 'remotion';
import {ReelText} from '../ReelText';
import {SceneFrame} from '../SceneFrame';
import {joined} from './ScriptScope';
export const joinedProps=(p:Record<string,unknown>)=>['text','from','to','name','lines','words'].some(k=>typeof p[k]==='string'?joined(p[k]):Array.isArray(p[k])&&(p[k] as unknown[]).some(joined));
export const JoinedType:React.FC<{kind:string;p:any}>=({kind,p})=>{
 const f=useCurrentFrame(),{width:W,height:H}=useVideoConfig();
 const start=p.at??0,dur=p.dur??18,t=f-start,q=Math.max(0,Math.min(1,t/dur)),out=1-Math.pow(1-q,4);
 const slots=['InlineChip','PartStack','SplitWord'].includes(kind);
 const stringWords=Array.isArray(p.words)&&p.words.every((w:unknown)=>typeof w==='string');
 const candidates=stringWords?p.words:typeof p.from==='string'?[p.from,p.to]:[p.text??p.name??''];
 const times=p.times??candidates.map((_:string,i:number)=>start+i*28);
 let k=0;times.forEach((at:number,i:number)=>{if(f>=at)k=Math.min(i,candidates.length-1);});
 if(kind==='LetterRewrite')k=f>=start+dur?1:0;
 const text=String(candidates[k]??''),words=text.split(/\s+/).filter(Boolean);
 const size=Math.min(p.size??110,W*.11),ink=p.color??p.ink??'#f1f3f5';
 if((t<0&&!slots)||(p.leaveAt!==undefined&&f>=p.leaveAt))return null;
 const x=p.x??W/2,y=p.y??H/2;
 const wordBuild=['InkLine','CornerLine','PartStack','StepWhip','FaceCycle','WordTicker','InlineChip','SplitWord'].includes(kind);
 const transform=slots?'none':kind==='StepWhip'?`translateX(${(1-out)*W*.2}px)`:kind==='FaceCycle'?`perspective(900px) rotateX(${(1-out)*65}deg)`:`translateY(${(1-out)*size*.25}px)`;
 const slotAt=Math.min(p.after??0,Math.max(0,words.length-1));
 const grow=p.grow?Math.max(0,Math.min(1,(f-p.grow.at)/(p.grow.dur??8))):0;
 const opening=Math.max(0,Math.min(1,t/(p.open??8)));
 const sw=size*((p.w??(kind==='PartStack'?2.2:1.5))+(p.grow?(p.grow.w-(p.w??1.5))*grow:0))*opening;
 const sh=size*((p.h??1)+(p.grow?(p.grow.h-(p.h??1))*grow:0));
 const pictures:Array<string|React.ReactNode>=p.pictures??[];
 const interval=p.every??(kind==='PartStack'?3:14);
 const index=p.swaps?p.swaps.filter((a:number)=>f>=a).length:p.times?Math.max(0,p.times.filter((a:number)=>f>=a).length-1):Math.max(0,Math.floor(t/interval));
 const draw=(node:string|React.ReactNode,at:number)=>typeof node==='string'?<Img src={/^(https?:|data:)/.test(node)?node:staticFile(node)} style={{width:'100%',height:'100%',objectFit:'cover'}}/>:<SceneFrame width={Math.max(1,sw)} height={Math.max(1,sh)} at={at} fit="cover">{node}</SceneFrame>;
 const slot=slots&&sw>.1&&pictures.length>0?<div style={{position:'relative',width:sw,height:sh,flexShrink:0,borderRadius:kind==='InlineChip'?size*.15:3,overflow:kind==='PartStack'?'visible':'hidden',background:p.chip??'#162734'}}>
  {kind==='PartStack'?pictures.slice(0,Math.min(pictures.length,index+1)).map((pic,i)=><div key={i} style={{position:'absolute',inset:0,transform:`translate(${i*3}px,${i*2}px) rotate(${i%2?4:-4}deg)`,border:`2px solid ${p.edge??'#eaf6f3'}`,boxShadow:'0 5px 12px #0005'}}>{draw(pic,start+i*interval)}</div>):draw(pictures[index%pictures.length],start+index*interval)}
 </div>:null;
 let indices=words.map((_,i)=>i);
 if(kind==='WordTicker')indices=indices.filter(i=>f>=(p.times?.[i]??start+i*8)).slice(-(p.keep??3));
 return <div data-reel-adaptation={kind} style={{position:'absolute',left:x,top:y,transform:'translate(-50%,-50%)',maxWidth:W*.9,width:'max-content',direction:'rtl'}}>
  <div style={{display:'flex',alignItems:'center',justifyContent:'center',gap:size*.18,transform,opacity:slots?1:Math.min(1,q*5)}}>
   {p.glyph??(typeof p.mark==='function'?p.mark(out):p.mark)}
   {wordBuild?<div style={{display:'flex',direction:'rtl',gap:'.26em',fontSize:size,flexWrap:'wrap',alignItems:'center',justifyContent:'center'}}>{indices.map(i=>{
    const at=slots?(Array.isArray(p.words)?p.words[i]??0:0):p.times?.[i]??start+i*(p.gap??7),a=Math.max(0,Math.min(1,(f-at)/Math.max(5,dur)));
    const tint=kind==='InkLine'&&p.tint?(Array.isArray(p.tint)?p.tint[i%p.tint.length]:p.tint==='heat'?'#e69475':ink):ink;
    return <React.Fragment key={i}><div style={{transform:`translateY(${(1-a)*size*.2}px)`,opacity:Math.min(1,a*4)}}><ReelText text={words[i]} language="ckb" direction="rtl" size={size} color={tint} weight={p.weight??500} motion="none"/></div>{i===slotAt?slot:null}</React.Fragment>;
   })}</div>:<div style={{clipPath:`inset(0 0 0 ${(1-out)*100}%)`}}><ReelText text={text} language="ckb" direction="rtl" size={size} color={ink} weight={p.weight??500} motion="none"/></div>}
  </div>
 </div>;
};
