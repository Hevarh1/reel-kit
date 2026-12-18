import React from 'react';
import {AbsoluteFill,useCurrentFrame,staticFile} from 'remotion';
import {ReelText} from '../../reel-kit/ReelText';
import {Camera,At} from '../../kit/camera';
import {ease,clamp} from '../../kit/motion';
import {FaceDive} from '../../kit/library/turns/FaceDive';
import {WhipGate} from '../../kit/library/turns/WhipGate';
import {GrowIris} from '../../kit/library/turns/GrowIris';
import {DepthField} from '../../kit/library/camera/DepthField';
import {PullTilt} from '../../kit/library/camera/PullTilt';
import {RackFocus} from '../../kit/library/camera/RackFocus';
import {LightSweep} from '../../kit/library/fx/LightSweep';
const mint='#a4ffe0',white='#f1f6f5',ground='#060b12';
const smooth=(f:number,a:number,d:number)=>ease.out(clamp((f-a)/d));
// Original moving light architecture over a reflective obsidian floor.
const LightWorld:React.FC<{variant?:number}>=({variant=0})=>{
 const f=useCurrentFrame(),drift=f*.12+variant*65;
 return <AbsoluteFill style={{background:ground,overflow:'hidden'}}><svg width="100%" height="100%" viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice"><defs>
 <radialGradient id={'air'+variant}><stop stopColor={variant===1?'#575299':'#236b65'} stopOpacity=".62"/><stop offset="1" stopColor={ground}/></radialGradient>
 <linearGradient id={'edge'+variant} x1="0" y1="0" x2="1" y2="1"><stop stopColor="#d8fff2"/><stop offset=".35" stopColor="#66cbbd"/><stop offset=".7" stopColor="#3c487f"/><stop offset="1" stopColor="#bdacff"/></linearGradient>
 <linearGradient id={'floor'+variant} x1="0" y1="0" x2="0" y2="1"><stop stopColor="#334855" stopOpacity=".55"/><stop offset="1" stopColor={ground}/></linearGradient>
 <filter id={'glow'+variant}><feGaussianBlur stdDeviation="17"/></filter></defs>
 <ellipse cx={550+Math.sin(f*.004)*80} cy="1010" rx="730" ry="800" fill={'url(#air'+variant+')'}/>
 <path d="M-100 1250 L1180 1250 L1400 1920 L-300 1920Z" fill={'url(#floor'+variant+')'}/>
 {Array.from({length:10},(_,i)=>{const z=((i+drift/180)%10)/10,s=.12+z*z*2.1,cx=540+Math.sin(variant*.9)*180*(1-s),cy=1050-100*(1-s),w=520*s,h=760*s,r=120*s;
 return <g key={i} opacity={.12+.6*z} transform={'translate('+cx+' '+cy+') rotate('+(variant===1?-16:12)+')'}><rect x={-w/2} y={-h/2} width={w} height={h} rx={r} fill="#080f19" fillOpacity=".08" stroke={'url(#edge'+variant+')'} strokeWidth={2+z*4}/></g>})}
 {Array.from({length:45},(_,i)=><circle key={i} cx={(i*317.17+f*(.08+i%3*.07))%1200-60} cy={(i*163.31)%1800} r={i%4===0?1.8:.8} fill="#c5efe9" opacity={.08+(i%4)*.04}/>)}
 <ellipse cx="540" cy="1450" rx="400" ry="40" fill={mint} opacity=".1" /></svg></AbsoluteFill>;
};
const Copy:React.FC<{text:string;at:number;sub?:string;top?:number}>=({text,at,sub,top=360})=><div style={{position:'absolute',left:90,right:90,top,zIndex:50000,textShadow:'0 4px 30px #000b'}}><ReelText text={text} language="ckb" at={at} duration={35} size={83} weight={650} color={white} motion="rise"/>{sub&&<ReelText text={sub} language="ckb" at={at+28} size={34} color="#b0c1cc" motion="focus" style={{marginTop:17}}/>}</div>;
const Opening=()=>{const f=useCurrentFrame();return <AbsoluteFill style={{background:ground}}>
 <Camera keys={[{f:0,zoom:1.95,rx:14,ry:-26,rz:9,y:190},{f:125,zoom:1,rx:0,ry:0,rz:0,y:0,curve:ease.out},{f:240,zoom:1.025,ry:0}]} origin="50% 57%">
 <At x={540} y={1080} z={-180}><div style={{width:700,height:700,borderRadius:'50%',background:'radial-gradient(ellipse,#559f9b44,transparent 68%)'}}/></At>
 {[0,1,2].map(i=><At key={i} x={540} y={1080} z={-i*65} rz={30}><div style={{width:520+i*32,height:520+i*32,clipPath:'polygon(25% 6.7%,75% 6.7%,100% 50%,75% 93.3%,25% 93.3%,0 50%)',background:i===0?'linear-gradient(150deg,#c0ffee,#264b57 20%,#101b2c 55%,#6b60a0)':'linear-gradient(120deg,#315b62,#09101b 40%,#6b60a066)'}}/></At>)}
 <At x={540} y={1500} z={-80}><div style={{height:70,width:610,background:'radial-gradient(ellipse,#80e9d944,transparent 65%)',transform:'rotateX(60deg)'}}/></At></Camera>
 <div style={{position:'absolute',top:265,left:90,right:90,opacity:smooth(f,40,30)}}><ReelText text="REEL KIT" size={25} weight={600} color={mint} motion="none" style={{letterSpacing:7}}/></div>
 <Copy text="بیرۆکەت بنووسە" sub="لە چەند وشەیەکەوە دەست پێ بکە" at={80}/>
 <div style={{position:'absolute',bottom:335,left:100,right:100,opacity:smooth(f,150,30)}}><ReelText text="بیرۆکەیەک. دەرفەتێکی نوێ." language="ckb" size={30} color="#a3b6bf" motion="none"/></div></AbsoluteFill>};
const Corridor=()=>{const f=useCurrentFrame();return <AbsoluteFill style={{background:ground}}>
 <RackFocus at={270} hold={0} snap={16} blur={7} push={.045} pushDur={240}><Camera keys={[{f:0,zoom:1.1,ry:-9,rz:4,x:-60},{f:270,zoom:1.1,ry:-9,rz:4,x:-60},{f:500,zoom:1.3,ry:12,rz:-5,x:70,curve:ease.inOut}]}><LightWorld/></Camera></RackFocus>
 {f>=280&&<Copy text="بیرۆکەت زیندوو بکەوە" sub="دەق، ڕەنگ، دەنگ — لە یەک ڕەوتدا" at={282}/>}
 <div style={{position:'absolute',left:150,right:150,top:1500,opacity:smooth(f,350,35)}}><ReelText text="جووڵەیەک کە سەرنج ڕادەکێشێت" language="ckb" size={32} color={mint} motion="none"/></div></AbsoluteFill>};
const FilmFrame:React.FC<{i:number;hero?:boolean}>=({i,hero=false})=><div style={{width:hero?440:350,height:hero?640:500,borderRadius:30,overflow:'hidden',border:'2px solid #a7d6d24d',background:ground,position:'relative',transform:'rotate('+(hero?0:(i%2?9:-12))+'deg)'}}><LightWorld variant={i%3}/><div style={{position:'absolute',inset:0,background:'linear-gradient(140deg,#ffffff19,transparent 38%,#0008)'}}/><div style={{position:'absolute',left:26,right:26,bottom:30,height:2,background:mint,opacity:.6}}/></div>;
const Field=()=>{const f=useCurrentFrame();const points=[[.13,.23,1.35],[.94,.29,1.8],[.08,.72,.9],[.87,.85,1.5],[.58,.08,2.4],[.54,.95,2.1]];return <AbsoluteFill style={{background:ground}}><div style={{position:'absolute',inset:0,background:'radial-gradient(ellipse at 50% 60%,#263a4e,#060b12 65%)'}}/>
 <DepthField at={554} dur={36} near={.45} drift={.13} pushAt={796} pushDur={36} blur={12} items={[...points.map(([x,y,depth],i)=>({x,y,depth,node:<FilmFrame i={i}/>})),{x:.5,y:.59,depth:1,fixed:true,node:<FilmFrame i={1} hero/>}]}/>
 <Copy text="بە زمانی خۆت" sub="بە کوردی. بە شێوازی خۆت." at={578} top={340}/>
 <div style={{position:'absolute',left:140,right:140,top:1540,zIndex:50000,opacity:smooth(f,660,30)*(1-smooth(f,780,18))}}><ReelText text="هەر بیرۆکەیەک، دیمەنێکی جیاواز" language="ckb" size={32} color="#bed2d8" motion="none"/></div></AbsoluteFill>};
const Finale=()=>{const f=useCurrentFrame(),lock=smooth(f,1090,80);return <AbsoluteFill style={{background:ground}}>
 <PullTilt at={860} dur={95} from={1.8} turn={-15} tilt={12} roll={-6} drift={120}><Camera keys={[{f:850,zoom:1.1,ry:8},{f:1120,zoom:.93,ry:-7},{f:1320,zoom:.98,ry:-3}]}><At x={540} y={1080} z={0} ry={-12} rz={-5}><LightSweep at={980} dur={70} w={650} h={920} radius={55} color={mint} strength={.24}><div style={{position:'absolute',inset:0,borderRadius:55,border:'2px solid #c2fbea88',overflow:'hidden'}}><LightWorld variant={1}/></div></LightSweep></At></Camera></PullTilt>
 <AbsoluteFill style={{background:'linear-gradient(180deg,#060b1299,transparent 45%,#060b12cc)',opacity:.7}}/>
 <Copy text="بیرۆکەت بکە بە ڤیدیۆ" at={914} top={335}/>
 <div style={{position:'absolute',top:820,left:90,right:90,transform:'translateY('+((1-lock)*35)+'px)',opacity:smooth(f,1000,45)}}><ReelText text="Reel Kit" size={144} weight={620} color={white} motion="none" style={{letterSpacing:-7,textShadow:'0 12px 70px #000'}}/><ReelText text="کەمتر بنووسە. زیاتر داهێنە." language="ckb" at={1085} duration={40} size={39} color={mint} motion="rise"/></div>
 <div style={{position:'absolute',top:1530,left:90,right:90,opacity:smooth(f,1170,30)}}><ReelText text="REEL KIT  /  MOTION FROM IDEAS" size={20} weight={500} color="#91a9b7" motion="none" style={{letterSpacing:3}}/></div></AbsoluteFill>};
export const Film:React.FC=()=>{const f=useCurrentFrame();const first=<FaceDive from={<Opening/>} to={<Corridor/>} at={240} dur={36} preview={80} x={540} y={1080} r={257} sides={6} rot={-30} solid="#152c38" color={mint} depth={.12}/>;const second=<WhipGate from={first} to={<Field/>} at={516} dir="left" dur={20} smear={24} land={18} enter={180}/>;return <AbsoluteFill style={{background:ground}}><GrowIris from={second} to={<Finale/>} at={832} dur={38} x={540} y={1133} shape="rounded" box={{w:440,h:640,r:30}} inner={.72} rim={mint}/><AbsoluteFill style={{pointerEvents:'none',background:'radial-gradient(ellipse,transparent 40%,#0007 100%)'}}/><div style={{position:'absolute',inset:0,opacity:.032,backgroundImage:'url('+staticFile('grain.png')+')',transform:'translate('+(f%3-1)+'px,'+(f%5-2)+'px) scale(1.01)'}}/></AbsoluteFill>};
export const JOINS=[{at:240,len:36},{at:516,len:40},{at:832,len:38}];
export const duration=1320;
