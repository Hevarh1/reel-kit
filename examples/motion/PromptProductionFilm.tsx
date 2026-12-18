/** Bilingual production-runner integration fixture; not a generated promo template. */
import React from 'react';
import {AbsoluteFill,Audio,staticFile} from 'remotion';
import {Camera} from '../../kit/camera';
import {RackFocus} from '../../kit/library/camera/RackFocus';
import {LightSweep} from '../../kit/library/fx/LightSweep';
import {CinematicWorld} from '../../reel-kit/CinematicWorld';
import {ReelText} from '../../reel-kit/ReelText';
export const Film:React.FC=()=> <AbsoluteFill style={{background:'#060b12'}}>
  <RackFocus at={8} snap={12} hold={0} blur={3}>
    <Camera keys={[{f:0,zoom:1.12,ry:-9},{f:119,zoom:1.03,ry:8}]}>
      <CinematicWorld variant={1}/>
    </Camera>
  </RackFocus>
  <div style={{position:'absolute',top:330,left:100,right:100,zIndex:50000}}>
    <ReelText text="بیرۆکەت بکە بە ڤیدیۆ" language="ckb" direction="rtl" size={78} weight={650} color="#f1f6f5" motion="rise"/>
    <ReelText text="ئەمە Reel Kit 2026 ـە" language="ckb" direction="rtl" size={38} color="#a4ffe0" at={18}/>
  </div>
  <div style={{position:'absolute',top:1320,left:100,right:100,zIndex:50000}}>
    <LightSweep at={55} dur={28} w={880} h={150} color="#a4ffe0" strength={.18}>
      <ReelText text="Bring your idea to life" language="en" direction="ltr" size={60} color="#f1f6f5" motion="rise"/>
    </LightSweep>
  </div>
  <Audio src={staticFile('proof.wav')}/>
</AbsoluteFill>;
export const JOINS:{at:number;len:number}[]=[];
export const duration=120;
