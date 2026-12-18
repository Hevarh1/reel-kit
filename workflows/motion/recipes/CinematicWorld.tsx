/** Original Reel Kit artwork. Optional scenery, not a fixed film template. */
import React,{useId} from 'react';
import {AbsoluteFill,useCurrentFrame} from 'remotion';
export const CinematicWorld:React.FC<{variant?:number;accent?:string;background?:string}>=({variant=0,accent='#a4ffe0',background='#060b12'})=>{
 const mint=accent,ground=background,uid=useId().replace(/[^a-zA-Z0-9_-]/g,'')+variant;
 const f=useCurrentFrame(),drift=f*.12+variant*65;
 return <AbsoluteFill style={{background:ground,overflow:'hidden'}}><svg width="100%" height="100%" viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice"><defs>
 <radialGradient id={'air'+uid}><stop stopColor={variant===1?'#575299':'#236b65'} stopOpacity=".62"/><stop offset="1" stopColor={ground}/></radialGradient>
 <linearGradient id={'edge'+uid} x1="0" y1="0" x2="1" y2="1"><stop stopColor="#d8fff2"/><stop offset=".35" stopColor="#66cbbd"/><stop offset=".7" stopColor="#3c487f"/><stop offset="1" stopColor="#bdacff"/></linearGradient>
 <linearGradient id={'floor'+uid} x1="0" y1="0" x2="0" y2="1"><stop stopColor="#334855" stopOpacity=".55"/><stop offset="1" stopColor={ground}/></linearGradient>
 <filter id={'glow'+uid}><feGaussianBlur stdDeviation="17"/></filter></defs>
 <ellipse cx={550+Math.sin(f*.004)*80} cy="1010" rx="730" ry="800" fill={'url(#air'+uid+')'}/>
 <path d="M-100 1250 L1180 1250 L1400 1920 L-300 1920Z" fill={'url(#floor'+uid+')'}/>
 {Array.from({length:10},(_,i)=>{const z=((i+drift/180)%10)/10,s=.12+z*z*2.1,cx=540+Math.sin(variant*.9)*180*(1-s),cy=1050-100*(1-s),w=520*s,h=760*s,r=120*s;
 return <g key={i} opacity={.12+.6*z} transform={'translate('+cx+' '+cy+') rotate('+(variant===1?-16:12)+')'}><rect x={-w/2} y={-h/2} width={w} height={h} rx={r} fill="#080f19" fillOpacity=".08" stroke={'url(#edge'+uid+')'} strokeWidth={2+z*4}/></g>})}
 {Array.from({length:45},(_,i)=><circle key={i} cx={(i*317.17+f*(.08+i%3*.07))%1200-60} cy={(i*163.31)%1800} r={i%4===0?1.8:.8} fill="#c5efe9" opacity={.08+(i%4)*.04}/>)}
 <ellipse cx="540" cy="1450" rx="400" ry="40" fill={mint} opacity=".1" /></svg></AbsoluteFill>;
};
