/** Locked camera and fixed frames: the changing imagery is the subject. */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {SceneFrame} from '../../reel-kit/SceneFrame';
import {ActiveScene} from '../../reel-kit/ActiveScene';
import {ReelText} from '../../reel-kit/ReelText';
export const Film:React.FC=()=> <AbsoluteFill style={{background:'#060b12'}}>
 <div style={{position:'absolute',top:245,left:90,right:90}}>
  <ReelText text="دیمەنەکانت زیندوو بکەوە" language="ckb" direction="rtl" size={68} color="#edf7f6" weight={600} motion="rise"/>
  <ReelText text="Bring every scene to life" language="en" direction="ltr" size={30} color="#9db9c5" at={12}/>
 </div>
 <div style={{position:'absolute',left:100,top:480}}><SceneFrame width={880} height={460} sceneWidth={1000} sceneHeight={700} fit="cover" name="assembling subject" style={{borderRadius:36,border:'1px solid #6da5a455'}}><ActiveScene kind="assembly"/></SceneFrame></div>
 <div style={{position:'absolute',left:100,top:1030}}><SceneFrame width={880} height={460} sceneWidth={1000} sceneHeight={700} fit="cover" name="evolving material" style={{borderRadius:36,border:'1px solid #6da5a455'}}><ActiveScene kind="flow" phase={.7} accent="#95d6e8" secondary="#a28ef3"/></SceneFrame></div>
 <div style={{position:'absolute',top:1555,left:90,right:90}}><ReelText text="بیرۆکە، پێکهاتن، جووڵە" language="ckb" direction="rtl" size={34} color="#a4ffe0" at={24}/></div>
</AbsoluteFill>;
export const JOINS:{at:number;len:number}[]=[];
export const duration=360;
