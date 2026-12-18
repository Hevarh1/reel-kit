/** Connected shots with one stable local clock per shot, during AND after handoffs. */
import React from 'react';
import {AbsoluteFill,Sequence,useCurrentFrame,useVideoConfig} from 'remotion';
import {FaceDive} from '../kit/library/turns/FaceDive';
import {GrowIris} from '../kit/library/turns/GrowIris';
import {WhipGate} from '../kit/library/turns/WhipGate';
export type DirectedShot={id:string;start:number;scene:React.ComponentType;enter?:{
 kind:'iris'|'face'|'whip';duration?:number;x?:number;y?:number;radius?:number;
 color?:string;direction?:'left'|'right'|'up'|'down';
}};
/** start is the incoming scene's first global frame, including its transition.
 * Children use useCurrentFrame normally. Their clock never restarts on landing.
 * Set centers/radii to the actual outgoing object, rather than using defaults blindly.
 */
export const CinematicSequence:React.FC<{shots:DirectedShot[];background?:string}>=({shots,background='#091323'})=>{
 const frame=useCurrentFrame(),{width,height}=useVideoConfig();
 if(!shots.length||shots[0].start!==0)throw new Error('Start the first directed shot at frame 0.');
 const ids=new Set<string>();
 shots.forEach((s,i)=>{
  if(ids.has(s.id)||!Number.isInteger(s.start)||s.start<0||(i>0&&s.start<=shots[i-1].start))throw new Error('Use unique shot IDs and increasing integer start frames.');
  ids.add(s.id);
  const d=s.enter?.duration??32;
  if(!Number.isInteger(d)||d<(s.enter?.kind==='whip'?4:2))throw new Error('Use integer durations: at least 4 frames for a whip, 2 for iris/face.');
  if(s.enter&&i+1<shots.length&&s.start+d>=shots[i+1].start)throw new Error('Finish a handoff before the next shot starts.');
 });
 let i=0;for(let n=1;n<shots.length;n++)if(frame>=shots[n].start)i=n;
 const draw=(index:number)=>{const shot=shots[index],Scene=shot.scene;return <Sequence key={shot.id} from={shot.start} layout="none" name={shot.id}><Scene/></Sequence>;};
 const shot=shots[i],e=shot.enter;
 if(i===0||!e)return <AbsoluteFill style={{background}}>{draw(i)}</AbsoluteFill>;
 const from=draw(i-1),to=draw(i),dur=e.duration??32,x=e.x??width/2,y=e.y??height*.53,r=e.radius??180;
 if(e.kind==='iris')return <GrowIris from={from} to={to} at={shot.start} dur={dur} x={x} y={y} r0={r} rim={e.color} inner={.85}/>;
 if(e.kind==='face')return <FaceDive from={from} to={to} at={shot.start} dur={dur} x={x} y={y} r={r} color={e.color} solid={background} depth={.15}/>;
 const land=Math.max(1,Math.min(12,dur-3)),travel=Math.max(1,dur-land-2);
 return <WhipGate from={from} to={to} at={shot.start} dur={travel} land={land} dir={e.direction??'left'} smear={18}/>;
};
