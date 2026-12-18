import React from 'react';
import {Sequence} from 'remotion';
/** A live local canvas. Layout AND time are local to the scene, not the outer
 * movie. Resizing/framing never freezes its children or turns them into a still.
 */
export const SceneFrame:React.FC<{width:number;height:number;sceneWidth?:number;sceneHeight?:number;at?:number;fit?:'contain'|'cover';name?:string;style?:React.CSSProperties;children:React.ReactNode}>=({width,height,sceneWidth=1920,sceneHeight=1080,at=0,fit='contain',name='live scene',style,children})=>{
 const s=fit==='cover'?Math.max(width/sceneWidth,height/sceneHeight):Math.min(width/sceneWidth,height/sceneHeight);
 return <div data-reel-scene-frame={name} style={{position:'relative',width,height,overflow:'hidden',...style}}>
 <Sequence from={at} layout="none" width={sceneWidth} height={sceneHeight} name={name}>
  <div style={{position:'absolute',width:sceneWidth,height:sceneHeight,left:(width-sceneWidth*s)/2,top:(height-sceneHeight*s)/2,transform:'scale('+s+')',transformOrigin:'0 0'}}>{children}</div>
 </Sequence></div>;
};
