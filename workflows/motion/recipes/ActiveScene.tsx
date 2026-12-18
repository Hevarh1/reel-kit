/** Original evolving scene artwork. Time lives INSIDE the artwork, independently
 * of any Camera/DepthField/Phone containing it. No CSS timers or frozen images.
 */
import React,{useId} from 'react';
import {AbsoluteFill,useCurrentFrame,useVideoConfig} from 'remotion';
export type ActiveSceneKind='assembly'|'flow'|'terrain'|'network';
export const ActiveScene:React.FC<{kind?:ActiveSceneKind;at?:number;speed?:number;phase?:number;accent?:string;secondary?:string;background?:string}>=({kind='assembly',at=0,speed=1,phase=0,accent='#a4ffe0',secondary='#a995f4',background='#070f1a'})=>{
 const frame=useCurrentFrame(),{fps}=useVideoConfig(),t=(frame-at)/fps*speed+phase;
 const id=useId().replace(/[^a-zA-Z0-9_-]/g,'');
 const v=(x:number,y:number,z:number)=>{const a=t*.42,c=Math.cos(a),s=Math.sin(a),xx=x*c+z*s,zz=-x*s+z*c,p=900/(900-zz);return [500+xx*p,350+y*p] as const;};
 const cycle=((t%7)+7)%7,build=Math.max(0,Math.min(1,cycle/2.8)),p=1-Math.pow(1-build,3);
 return <AbsoluteFill data-reel-content="live" data-reel-scene={kind} style={{background,overflow:'hidden'}}><svg viewBox="0 0 1000 700" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
 <defs><radialGradient id={'air'+id}><stop stopColor={secondary} stopOpacity=".27"/><stop offset="1" stopColor={background}/></radialGradient><linearGradient id={'ink'+id} x1="0" y1="0" x2="1" y2="1"><stop stopColor={accent}/><stop offset="1" stopColor={secondary}/></linearGradient></defs>
 <rect width="1000" height="700" fill={'url(#air'+id+')'}/>
 {kind==='assembly'&&<>
  {Array.from({length:16},(_,i)=>{const a=i*Math.PI/8,r=190+(i%2)*32;const target=[[Math.cos(a)*r,Math.sin(a)*r,Math.sin(a*2)*95],[Math.cos(a+.4)*r,Math.sin(a+.4)*r,Math.cos(a*2)*90],[0,0,90]];const fly=(1-p)*(430+i%3*70),rot=(1-p)*(i%2?1:-1)*1.1;
   const points=target.map(([x,y,z])=>v(x+Math.cos(a+rot)*fly,y+Math.sin(a+rot)*fly,z+(1-p)*150)).map(q=>q.join(',')).join(' ');
   return <polygon key={i} points={points} fill={i%3?accent:secondary} fillOpacity={.17+(i%4)*.12} stroke={i%3?accent:secondary} strokeWidth="1.8"/>;})}
  {Array.from({length:45},(_,i)=>{const a=i*2.399+t*.5,r=(1-p)*360+90+(i%7)*12;const x=500+Math.cos(a)*r,y=350+Math.sin(a)*r*.78;return <circle key={i} cx={x} cy={y} r={1.5+i%3} fill={accent} opacity={.35+Math.sin(t*2+i)*.2}/>;})}
  <ellipse cx="500" cy="615" rx={150+80*p} ry="14" fill={accent} opacity=".12"/>
 </>}
 {(kind==='flow'||kind==='terrain')&&<>
  <circle cx={500+Math.sin(t*.6)*190} cy={220+Math.cos(t*.8)*65} r={80+Math.sin(t*.7)*20} fill={secondary} opacity=".72"/>
  {Array.from({length:15},(_,j)=>{const pts=Array.from({length:46},(_,i)=>{const x=i*24;const y=290+j*27+Math.sin(x*.008+t*(kind==='flow'?1.6:.65)+j*.35)*(35+j*1.1)+Math.sin(x*.021-t*.8+j*.2)*10;return [x,y];});const line='M'+pts.map(q=>q.join(',')).join('L');return <path key={j} d={kind==='flow'?line+'L1080,720H-40Z':line} fill={kind==='flow'?background:'none'} stroke={j%4?accent:secondary} strokeWidth={kind==='flow'?2.8:1.5} opacity={.2+j*.045}/>;})}
  {Array.from({length:22},(_,i)=>{const x=((i*97+t*80)%1100)-50,y=340+Math.sin(x*.008+t*1.6+i*.2)*70+(i%5)*42;return <circle key={i} cx={x} cy={y} r={2+i%3} fill={accent} opacity=".7"/>;})}
 </>}
 {kind==='network'&&<>
  {Array.from({length:9},(_,i)=>{const a=i*2.399,r=100+(i%3)*110,x=500+Math.cos(a)*r,y=350+Math.sin(a)*r*.8,q=Math.max(0,Math.min(1,(cycle-i*.22)/.7));const cx=500+Math.sin(t+i)*110,cy=350+Math.cos(t+i)*110;return <g key={i}><path d={'M500 350Q'+cx+' '+cy+' '+x+' '+y} pathLength="1" stroke={accent} strokeWidth="3" strokeDasharray="1" strokeDashoffset={1-q} fill="none" opacity=".55"/>{[0,.35,.7].map((phase,j)=>{const u=((t*.55+i*.11+phase)%1+1)%1,v=1-u,px=v*v*500+2*v*u*cx+u*u*x,py=v*v*350+2*v*u*cy+u*u*y;return <g key={j} opacity={q}><circle cx={px} cy={py} r={14} fill={accent} opacity={.16}/><circle cx={px} cy={py} r={7} fill={j%2?accent:secondary}/></g>;})}<circle cx={x} cy={y} r={14+6*Math.sin(t*2-i)**2} fill={i%2?accent:secondary} opacity={q}/><circle cx={x} cy={y} r={28+8*Math.sin(t-i)} fill="none" stroke={accent} opacity={q*.3}/></g>;})}
  <circle cx="500" cy="350" r={40+8*Math.sin(t*1.5)} fill={'url(#ink'+id+')'}/>
 </>}
 </svg></AbsoluteFill>;
};
