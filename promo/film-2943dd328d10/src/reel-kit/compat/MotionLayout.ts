import {useTextLayout} from '../../kit/type';
import {joined,motionUnits} from './ScriptScope';
/** Preserve glyph shaping: char choreography becomes word choreography in joined scripts. */
export const useMotionLayout:typeof useTextLayout=(text,style)=>{
 const L=useTextLayout(text,style);
 if(!joined(text)||!L.ready)return L;
 let offset=0;
 const chars=motionUnits(text).map(unit=>{
  const run=L.chars.slice(offset,offset+Array.from(unit).length);offset+=Array.from(unit).length;
  const x=Math.min(...run.map(g=>g.x)),y=Math.min(...run.map(g=>g.y));
  const right=Math.max(...run.map(g=>g.x+g.width)),bottom=Math.max(...run.map(g=>g.y+g.height));
  const box={x,y,width:right-x,height:bottom-y,cx:(x+right)/2,cy:(y+bottom)/2};
  return {...box,ink:box,baseline:L.baseline,xMid:L.xMid};
 });
 return {...L,chars};
};
