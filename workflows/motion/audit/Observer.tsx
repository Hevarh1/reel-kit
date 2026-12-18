import React,{useEffect,useState} from 'react';
import {continueRender,delayRender} from 'remotion';
/** Evidence from the actual composed DOM, not source-inventory assertions. */
export const Observer:React.FC<{name:string;language:string;frame:number}>=({name,language,frame})=>{
 const [handle]=useState(()=>delayRender('audit visible text'));
 useEffect(()=>{requestAnimationFrame(()=>{
  const scope=document.querySelector('[data-reel-scene-frame]')!;
  const bounds=scope.getBoundingClientRect(),walker=document.createTreeWalker(scope,NodeFilter.SHOW_TEXT);
  let node:Node|null,arabicNodes=0,latinNodes=0;const fragmented=new Set<Element>();const fonts=new Set<string>();
  while((node=walker.nextNode())){
   const el=node.parentElement;if(!el)continue;const text=node.textContent?.trim()??'';if(!text||text===name)continue;
   const cs=getComputedStyle(el),rect=el.getBoundingClientRect();
   if(cs.visibility==='hidden'||cs.display==='none'||Number(cs.opacity)<.05||rect.width===0||rect.right<bounds.left||rect.left>bounds.right||rect.bottom<bounds.top||rect.top>bounds.bottom)continue;
   if(/[\u0600-\u06ff]/u.test(text)){arabicNodes++;fonts.add(cs.fontFamily);
    const parent=el.parentElement;if(parent&&[...parent.children].filter(c=>/^[\u0600-\u06ff]$/u.test(c.textContent?.trim()??'')&&getComputedStyle(c).display==='inline-block').length>=3)fragmented.add(parent);
   }else if(/[A-Za-z]/.test(text))latinNodes++;
  }
  console.log('REEL_AUDIT_DOM '+JSON.stringify({name,language,frame,arabicNodes,latinNodes,fragmentedParents:fragmented.size,fonts:[...fonts],portraitFrame:{width:Math.round(bounds.width),height:Math.round(bounds.height)}}));
  continueRender(handle);
 });},[handle]);return null;
};
